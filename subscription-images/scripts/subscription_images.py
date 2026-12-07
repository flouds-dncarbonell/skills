#!/usr/bin/env python3
"""Generate images only through OAuth subscription providers on local 9router."""
import argparse
import base64
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import struct
import sys
import time
import tomllib
import urllib.error
import urllib.parse
import urllib.request

DEFAULTS = {'gemini': 'ag/gemini-nano-banana-2.1', 'codex': 'cx/gpt-image-2.6-sunburst'}
MAX_RESPONSE = 100 * 1024 * 1024


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())


def local_url():
    path = Path.home()/'.codex/config.toml'
    config = tomllib.loads(path.read_text()) if path.exists() else {}
    provider = config.get('model_providers', {}).get('9router', {})
    url = provider.get('base_url', 'http://127.0.0.1:20128/v1').rstrip('/')
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme != 'http' or parsed.hostname not in ('127.0.0.1', 'localhost', '::1') or parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError('Expected a local HTTP 9router URL without embedded credentials')
    root = urllib.parse.urlunsplit((parsed.scheme, parsed.netloc, '', '', ''))
    return root, provider.get('http_headers', {})


def cli_headers():
    data = Path(os.environ.get('DATA_DIR', str(Path.home()/'.9router')))
    machine = (data/'machine-id').read_text().strip()
    secret = (data/'auth/cli-secret').read_text().strip()
    token = hashlib.sha256((machine+'9r-cli-auth'+secret).encode()).hexdigest()[:16]
    return {'x-9r-cli-token': token}


def request_json(root, path, headers, body=None, timeout=30):
    request = urllib.request.Request(root+path, data=None if body is None else json.dumps(body).encode(), headers={'Content-Type': 'application/json', **headers})
    try:
        with OPENER.open(request, timeout=timeout) as response:
            raw = response.read(MAX_RESPONSE+1)
        if len(raw) > MAX_RESPONSE:
            raise ValueError('Router response exceeds 100 MiB')
        return json.loads(raw)
    except urllib.error.HTTPError as error:
        raw = error.read(6000).decode(errors='replace')
        try:
            data = json.loads(raw)
            detail = data.get('error', data.get('message', ''))
            message = detail.get('message', str(detail)) if isinstance(detail, dict) else str(detail)
        except ValueError:
            message = 'Router returned a non-JSON error'
        for value in headers.values():
            if value and len(value) >= 8:
                message = message.replace(value, '[redacted]')
        message = re.sub(r'(?i)bearer\s+[A-Za-z0-9_.~-]+', 'Bearer [redacted]', message)
        raise RuntimeError(f'HTTP {error.code}: {message[:1800]}') from None


def image_info(data):
    if data.startswith(b'\x89PNG\r\n\x1a\n') and len(data) >= 33 and data[12:16] == b'IHDR':
        width, height = struct.unpack('>II', data[16:24])
        if width <= 0 or height <= 0 or b'IEND' not in data[-32:]:
            raise ValueError('Invalid or incomplete PNG')
        return 'image/png', '.png', [width, height]
    if data.startswith(b'\xff\xd8\xff') and data.endswith(b'\xff\xd9'):
        return 'image/jpeg', '.jpg', None
    if data.startswith(b'RIFF') and data[8:12] == b'WEBP' and len(data) >= 20:
        return 'image/webp', '.webp', None
    raise ValueError('No complete supported PNG/JPEG/WebP image')


def image_from_response(item):
    encoded = item.get('b64_json')
    if encoded:
        if encoded.startswith('data:'):
            encoded = encoded.split(',', 1)[1]
        return base64.b64decode(encoded, validate=True)
    url = item.get('url')
    parsed = urllib.parse.urlsplit(url or '')
    if parsed.scheme != 'https' or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError('No base64 image or valid HTTPS image URL in response')
    # Signed/public URL only, without router authentication headers.
    with OPENER.open(url, timeout=60) as response:
        data = response.read(MAX_RESPONSE+1)
    if len(data) > MAX_RESPONSE:
        raise ValueError('Image download exceeds 100 MiB')
    return data


def status(args):
    root, headers = local_url()
    connections = request_json(root, '/api/providers', cli_headers()).get('connections', [])
    report = {'router': root, 'providers': {}}
    for name, identity in [('gemini', 'antigravity'), ('codex', 'codex')]:
        accounts = [c for c in connections if c.get('provider') == identity]
        blocker = model_routing_blocker(DEFAULTS[name])
        report['providers'][name] = {'default_image_model': DEFAULTS[name], 'connected_accounts': len(accounts), 'active_accounts': sum(c.get('isActive') is True for c in accounts), 'availability': 'blocked by installed router' if blocker else 'requires successful image generation to confirm', 'routing_blocker': blocker}
    report['note'] = 'No generation requested. Text /v1/models can omit image-only models. Subscription quota is not an API dollar price.'
    return report


def model_routing_blocker(model):
    """Detect 9router 0.5.128's silent substitution of Nano Banana 2.1."""
    if model != 'ag/gemini-nano-banana-2.1':
        return None
    executable = shutil.which('9router')
    if not executable:
        return 'Cannot inspect local 9router image routing for Nano Banana 2.1. Update the router or explicitly choose a supported model; no automatic downgrade.'
    package = Path(executable).resolve().parent
    route = package/'app/.next-cli-build/server/app/api/v1/images/generations/route.js'
    try:
        code = route.read_text()
    except OSError:
        return 'Cannot verify that this router forwards Nano Banana 2.1 unchanged. No automatic downgrade; verify the installed image adapter first.'
    legacy = r'/image|imagen|image-generation/i.test(a||"")?a:"gemini-3.1-flash-image"'
    if legacy in code:
        return 'Installed 9router silently maps gemini-nano-banana-2.1 to gemini-3.1-flash-image. Generation blocked before consuming quota. Update the Antigravity image adapter, or explicitly select --model ag/gemini-3.1-flash-image if the older model is wanted.'
    if not re.search(r'/[^/]*nano-banana[^/]*/i\.test\(a\|\|""\)\?a:', code):
        return 'Unrecognized Nano Banana routing. Confirm that gemini-nano-banana-2.1 is forwarded unchanged before enabling this model.'
    executor = package/'app/.next-cli-build/server/chunks/9777.js'
    try:
        native_images = executor.read_text()
    except OSError:
        return 'Cannot verify native image request wrapping for Nano Banana 2.1 in this router build. Verify the Antigravity executor before generating.'
    if 'H=[/image/i,/imagen/i,/image-generation/i,/nano-banana/i]' not in native_images:
        return 'Installed Antigravity executor does not recognize Nano Banana 2.1 as an image model. Update the native image request wrapping before generating.'
    return None


def build_body(args):
    model = args.model or DEFAULTS[args.provider]
    pattern = r'ag/(?:gemini-nano-banana-2\.1|gemini-[A-Za-z0-9.-]*image[A-Za-z0-9.-]*|imagen-[A-Za-z0-9.-]+)' if args.provider == 'gemini' else r'cx/gpt-image-[A-Za-z0-9.-]+'
    if not re.fullmatch(pattern, model):
        raise ValueError('Use an image model of the selected subscription provider; text models, combos and paid API providers are not accepted')
    prompt = Path(args.prompt_file).read_text() if args.prompt_file else args.prompt
    if not prompt or not prompt.strip():
        raise ValueError('Prompt cannot be empty')
    body = {'model': model, 'prompt': prompt, 'n': 1}
    if args.provider == 'gemini':
        if args.quality or args.size:
            raise ValueError('--quality and --size are Codex options; use --aspect for Gemini')
        if args.aspect:
            body['aspect_ratio'] = args.aspect
    else:
        if args.aspect:
            raise ValueError('--aspect is a Gemini option; describe composition in the Codex prompt or use --size')
        if args.size and args.size != 'auto' and not re.fullmatch(r'[1-9]\d{2,4}x[1-9]\d{2,4}', args.size):
            raise ValueError('--size must be auto or WIDTHxHEIGHT')
        body.update(size=args.size or 'auto', quality=args.quality or 'auto', output_format='png')
    if len(args.reference) > 10:
        raise ValueError('At most 10 reference images are supported')
    references = []
    images = []
    total_bytes = 0
    for name in args.reference:
        path = Path(name).expanduser().resolve()
        total_bytes += path.stat().st_size
        if total_bytes > 20*1024*1024:
            raise ValueError('Reference files exceed 20 MiB combined')
        raw = path.read_bytes()
        mime, suffix, dimensions = image_info(raw)
        images.append('data:'+mime+';base64,'+base64.b64encode(raw).decode())
        references.append({'path': str(path), 'sha256': hashlib.sha256(raw).hexdigest()})
    if images:
        body['images'] = images
    return body, references


def generate(args):
    body, references = build_body(args)
    requested = Path(args.out).expanduser().resolve()
    if requested.suffix.lower() not in ('.png', '.jpg', '.jpeg', '.webp'):
        raise ValueError('--out must name a PNG, JPEG or WebP file')
    if args.timeout <= 0:
        raise ValueError('--timeout must be positive')
    candidates = [requested.with_suffix(s) for s in ('.png', '.jpg', '.jpeg', '.webp')]
    metadata_path = requested.with_suffix('.metadata.json')
    if any(p.exists() for p in candidates+[requested, metadata_path]):
        raise ValueError('Output or sibling image/metadata exists; choose a new versioned filename')
    safe_body = {k:v for k,v in body.items() if k != 'images'}
    if args.dry_run:
        return {'dry_run': True, 'provider': args.provider, 'body': safe_body, 'references': references, 'requested_output': str(requested), 'routing_blocker': model_routing_blocker(body['model'])}
    blocker = model_routing_blocker(body['model'])
    if blocker:
        raise ValueError(blocker)
    root, headers = local_url()
    requested.parent.mkdir(parents=True, exist_ok=True)
    with metadata_path.open('x') as output:
        json.dump({'status':'pending','provider':args.provider,'started_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),**safe_body,'references':references},output,ensure_ascii=False,indent=2)
    started = time.monotonic()
    try:
        response = request_json(root, '/v1/images/generations', headers, body, args.timeout)
        items = response.get('data') or []
        if not items:
            raise ValueError('Provider returned no image data')
        raw = image_from_response(items[0])
        mime, suffix, dimensions = image_info(raw)
        destination = requested.with_suffix(suffix)
        with destination.open('xb') as output:
            output.write(raw)
        metadata = {'status':'success','provider':args.provider,'model':body['model'],'router':root,'seconds':round(time.monotonic()-started,3),'mime_type':mime,'dimensions':dimensions,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'path':str(destination),'prompt':body['prompt'],'parameters':{k:v for k,v in safe_body.items() if k!='prompt'},'references':references,'usage_reported':response.get('usage'),'completed_at':datetime.datetime.now(datetime.timezone.utc).isoformat()}
        metadata_path.write_text(json.dumps(metadata,ensure_ascii=False,indent=2)+'\n')
        return {k:metadata[k] for k in ['status','provider','model','seconds','mime_type','dimensions','bytes','path']} | {'metadata':str(metadata_path)}
    except Exception as error:
        metadata_path.write_text(json.dumps({'status':'failed','provider':args.provider,'model':body['model'],'error':str(error),'seconds':round(time.monotonic()-started,3),'prompt':body['prompt'],'references':references,'note':'Not retried. Timeout does not prove upstream cancellation; retry may consume quota again.'},ensure_ascii=False,indent=2)+'\n')
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('status', help='Inspect connected providers without generation')
    gen = commands.add_parser('generate', help='Generate one image using subscription quota')
    gen.add_argument('--provider', choices=DEFAULTS, default='gemini')
    gen.add_argument('--model')
    prompts = gen.add_mutually_exclusive_group(required=True)
    prompts.add_argument('--prompt')
    prompts.add_argument('--prompt-file')
    gen.add_argument('--out', required=True)
    gen.add_argument('--reference', action='append', default=[])
    gen.add_argument('--aspect', choices=['1:1','16:9','9:16','4:3','3:4','3:2','2:3','4:5','5:4','21:9'])
    gen.add_argument('--size')
    gen.add_argument('--quality', choices=['auto','low','medium','high'])
    gen.add_argument('--timeout', type=int, default=240)
    gen.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    try:
        result = status(args) if args.command=='status' else generate(args)
        print(json.dumps(result,ensure_ascii=False,indent=2))
    except Exception as error:
        print(json.dumps({'ok':False,'error':str(error)},ensure_ascii=False),file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

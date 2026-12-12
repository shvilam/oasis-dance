"""Manual Oasis mesh export for Google/Apple sign-in (no automated browser).

1. Run this script; it prints a sign-in link.
2. Open the link in your normal Chrome with DevTools Network open + "Preserve log".
3. Sign in. The last request to mixtiles.auth... returns a 302 whose
   "location" header starts with rainmaker://  -> copy that whole value.
4. Paste it here within a few minutes. Only mesh keys are saved.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import export_credentials as ec
from export_credentials import LoginSession, exchange_and_export, write_export, ExportError
# Google/Apple are registered on the Oasis custom domain, not the default Cognito domain.
ec.AUTH = 'https://applogin.heyoasis.com'

def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    target = Path(args[0] if args else '~/oasis-credentials.json').expanduser()
    if target.exists():
        print(f'{target} already exists; pass another path.'); return 1
    idp = 'SignInWithApple' if '--apple' in sys.argv else 'Google'
    s = LoginSession()
    link = s.url + '&identity_provider=' + idp
    print('\n1) Open this link in your normal Chrome (DevTools > Network > Preserve log ON):\n')
    print(link)
    print('\n2) Sign in. Then in DevTools filter for "rainmaker" (or find the last request to applogin.heyoasis.com with status 302),')
    print('   open Headers > Response Headers > location, copy the whole rainmaker://... value.\n')
    url = input('3) Paste it here and press Enter: ').strip().strip('"\'')
    try:
        code = s.code_from_callback(url)
        payload = exchange_and_export(s, code)
        write_export(target, payload)
    except ExportError as e:
        print('Export not completed:', e); return 1
    print(f'Saved {len(payload["meshes"])} mesh network(s) to {target}. Keep it private.')
    return 0

if __name__ == '__main__':
    raise SystemExit(main())

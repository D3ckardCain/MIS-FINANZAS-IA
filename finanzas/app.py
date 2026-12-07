"""Aplicación web local sin servicios externos: python -m finanzas.app."""
import argparse
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import secrets
from urllib.parse import unquote, urlsplit

from .intake import Inbox, MAX_UPLOAD
from .book import FinancialBook
from .crypto_book import CryptoBook
from .rate_conditions import published_conditions

WEB = Path(__file__).with_name('web')
MAX_REVIEW_JSON = 2 * 1024 * 1024


def make_server(path, port=0):
    token = secrets.token_urlsafe(32)

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass  # Nunca escribir nombres, claves ni documentos en logs HTTP.

        def reply(self, status, body, mime='application/json; charset=utf-8', **headers):
            if not isinstance(body, bytes): body = json.dumps(body, ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header('Content-Type', mime)
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('X-Frame-Options', 'DENY')
            self.send_header('Content-Security-Policy', "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
            for key, value in headers.items(): self.send_header(key.replace('_', '-'), value)
            self.end_headers()
            self.wfile.write(body)

        def authorized(self, mutate=False):
            # Host exacto impide acceso mediante DNS rebinding; origen/token cierran POST externos.
            expected = f'127.0.0.1:{self.server.server_port}'
            if self.headers.get('Host') != expected:
                self.reply(403, {'error': 'Acceso local requerido'}); return False
            origin = self.headers.get('Origin')
            if origin and origin != 'http://'+expected:
                self.reply(403, {'error': 'Origen no permitido'}); return False
            if mutate and not secrets.compare_digest(self.headers.get('X-Local-Token', ''), token):
                self.reply(403, {'error': 'Vuelve a abrir la aplicación'}); return False
            return True

        def do_GET(self):
            if not self.authorized(): return
            route = urlsplit(self.path).path
            try:
                if route in ('/', '/app.js', '/app.css','/crypto.js','/dashboard.js'):
                    name = 'index.html' if route == '/' else route[1:]
                    mime = {'index.html': 'text/html', 'app.js': 'text/javascript', 'crypto.js':'text/javascript','dashboard.js':'text/javascript','app.css': 'text/css'}[name]
                    self.reply(200, (WEB/name).read_bytes(), mime+'; charset=utf-8'); return
                with Inbox(path) as inbox:
                    if route == '/api/state':
                        self.reply(200, dict(token=token, catalog=inbox.catalog(), documents=inbox.list())); return
                    if route == '/api/rate-conditions':
                        self.reply(200,published_conditions()); return
                    if route == '/api/crypto':
                        with CryptoBook(path) as book:self.reply(200,book.summary())
                        return
                    if route == '/api/crypto/transfers/suggestions':
                        with CryptoBook(path) as book:self.reply(200,dict(suggestions=book.transfer_suggestions()))
                        return
                    if route == '/api/book':
                        with FinancialBook(path) as book: self.reply(200, book.summary())
                        return
                    if route == '/api/book/transfers':
                        with FinancialBook(path) as book: self.reply(200, book.transfer_overview())
                        return
                    if route == '/api/book/evolution':
                        with FinancialBook(path) as book: self.reply(200, book.evolution())
                        return
                    if route == '/api/plata-credit':
                        from .plata_credit import PlataCreditBook
                        with PlataCreditBook(path) as book:self.reply(200,book.summary())
                        return
                    if route == '/api/plata-credit/payments':
                        from .plata_credit import PlataCreditBook
                        with PlataCreditBook(path) as book:self.reply(200,book.payment_overview())
                        return
                    if route.startswith('/api/documents/'):
                        parts = route.split('/')
                        identifier = parts[3]
                        if len(parts) == 5 and parts[4] == 'crypto-plan':
                            with CryptoBook(path) as book:self.reply(200,book.preview(identifier))
                            return
                        if len(parts) == 5 and parts[4] == 'plan':
                            with FinancialBook(path) as book: self.reply(200, book.preview(identifier))
                            return
                        if len(parts) == 5 and parts[4] == 'confirmed':
                            with FinancialBook(path) as book: self.reply(200, book.confirmed_plan(identifier) or {})
                            return
                        if len(parts) == 7 and parts[4] == 'image' and parts[5] == 'page':
                            data=inbox.original(identifier)
                            if inbox.get(identifier)['result'].get('format')!='image':raise ValueError('El documento no es una imagen.')
                            from PIL import Image
                            from io import BytesIO
                            try:
                                with Image.open(BytesIO(data)) as image:
                                    page_count=int(getattr(image,'n_frames',1))
                                    if image.format!='TIFF' or not 1<page_count<=20:
                                        raise ValueError('El original no es un TIFF multipágina admitido.')
                                    page_number=int(parts[6])
                                    if not 1<=page_number<=page_count:raise ValueError('Número de página fuera de rango.')
                                    image.seek(page_number-1)
                                    if image.width*image.height>30_000_000:raise ValueError('Página demasiado grande para previsualizar.')
                                    page=image.convert('RGBA')
                                    white=Image.new('RGBA',page.size,'white');white.alpha_composite(page)
                                    output=BytesIO();white.convert('RGB').save(output,format='PNG')
                            except OSError as error:raise ValueError('Imagen original no legible.') from error
                            self.reply(200,output.getvalue(),'image/png');return
                        if len(parts) == 5 and parts[4] == 'image':
                            data=inbox.original(identifier)
                            if inbox.get(identifier)['result'].get('format')!='image':raise ValueError('El documento no es una imagen.')
                            from PIL import Image
                            from io import BytesIO
                            try:
                                with Image.open(BytesIO(data)) as image:mime=Image.MIME.get(image.format)
                            except OSError as error:raise ValueError('Imagen original no legible.') from error
                            if not mime or not mime.startswith('image/'):raise ValueError('Formato de imagen no admitido.')
                            self.reply(200,data,mime);return
                        if len(parts) == 5 and parts[4] == 'original':
                            data = inbox.original(identifier)
                            mime = 'application/pdf' if data[:1024].lstrip().startswith(b'%PDF-') else 'application/octet-stream'
                            self.reply(200, data, mime, Content_Disposition='attachment; filename="documento-original"'); return
                        if len(parts) == 4:
                            self.reply(200, inbox.get(identifier)); return
                self.reply(404, {'error': 'Ruta no encontrada'})
            except ValueError as error:
                self.reply(404, {'error': str(error)})

        def do_POST(self):
            if not self.authorized(mutate=True): return
            route = urlsplit(self.path).path
            try:
                length = int(self.headers.get('Content-Length', '0'))
                investment_plan = route.startswith('/api/documents/') and route.rsplit('/', 1)[-1] in ('plan', 'confirm', 'credit-plan', 'credit-confirm')
                maximum = MAX_UPLOAD if route == '/api/upload' else MAX_REVIEW_JSON if investment_plan else 8192
                if not 0 < length <= maximum:
                    limit = '32 MiB' if route == '/api/upload' else '2 MiB' if investment_plan else '8 KiB'
                    self.reply(413, {'error': f'Tamaño de solicitud no admitido (máximo {limit})'}); return
                content = self.rfile.read(length)
                if len(content) != length: raise ValueError('Carga incompleta: reintenta')
                with Inbox(path) as inbox:
                    if route == '/api/upload':
                        self.reply(201, inbox.upload(content, unquote(self.headers.get('X-Filename', 'documento')))); return
                    payload = json.loads(content)
                    if route in ('/api/plata-credit/payment-plan','/api/plata-credit/payment-confirm'):
                        from .plata_credit import PlataCreditBook
                        with PlataCreditBook(path) as book:
                            args=dict(payment_id=payload.get('payment_id'),payment_ids=payload.get('payment_ids'),cash_movement_id=payload.get('cash_movement_id'),
                                cash_movement_ids=payload.get('cash_movement_ids'),ownership_confirmed=payload.get('ownership_confirmed'),
                                relationship_confirmed=payload.get('relationship_confirmed'))
                            result=(book.confirm_payment_link(**args,plan_hash=payload.get('plan_hash')) if route.endswith('payment-confirm')
                                else book.payment_plan(**args))
                            self.reply(200,result)
                        return
                    if route in ('/api/book/transfers/plan','/api/book/transfers/confirm'):
                        with FinancialBook(path) as book:
                            args=dict(ownership_confirmed=payload.get('ownership_confirmed'))
                            if route.endswith('/confirm'):args['plan_hash']=payload.get('plan_hash')
                            fn=book.confirm_transfer if route.endswith('/confirm') else book.transfer_plan
                            self.reply(200,fn(payload.get('outgoing_id'),payload.get('incoming_id'),**args))
                        return
                    if route in ('/api/crypto/transfers/plan','/api/crypto/transfers/confirm'):
                        with CryptoBook(path) as book:
                            args=dict(ownership_confirmed=payload.get('ownership_confirmed'))
                            if route.endswith('/confirm'):args['plan_hash']=payload.get('plan_hash')
                            fn=book.confirm_transfer if route.endswith('/confirm') else book.transfer_plan
                            self.reply(200,fn(payload.get('outgoing_id'),payload.get('incoming_id'),**args))
                        return
                    if route in ('/api/crypto/transfers/group-plan','/api/crypto/transfers/group-confirm'):
                        with CryptoBook(path) as book:
                            args=dict(outgoing_ids=payload.get('outgoing_ids'),incoming_ids=payload.get('incoming_ids'),ownership_confirmed=payload.get('ownership_confirmed'))
                            if route.endswith('/group-confirm'):args['plan_hash']=payload.get('plan_hash')
                            fn=book.confirm_transfer_group if route.endswith('/group-confirm') else book.transfer_group_plan
                            self.reply(200,fn(**args))
                        return
                    if route == '/api/group':
                        inbox.set_group(payload['institution'], payload['category'])
                        self.reply(200, inbox.catalog()); return
                    parts = route.split('/')
                    if len(parts) == 5 and parts[:3] == ['', 'api', 'documents']:
                        identifier, action = parts[3:]
                        if action in ('crypto-plan','crypto-confirm'):
                            with CryptoBook(path) as book:
                                if action=='crypto-plan':self.reply(200,book.preview(identifier,revision=payload['revision'],review=payload.get('review')))
                                else:self.reply(200,book.confirm(identifier,revision=payload['revision'],review=payload.get('review'),plan_hash=payload.get('plan_hash')))
                            return
                        if action in ('credit-plan','credit-confirm'):
                            from .plata_credit import PlataCreditBook
                            with PlataCreditBook(path) as book:
                                if action=='credit-plan':
                                    self.reply(200,book.preview(identifier,revision=payload['revision'],review=payload.get('credit_review')))
                                else:
                                    self.reply(200,book.confirm(identifier,revision=payload['revision'],plan_hash=payload['plan_hash'],review=payload.get('credit_review')))
                            return
                        if action=='wallet-identify':
                            self.reply(200,inbox.identify_wallet(identifier,expected_revision=payload['revision'],acknowledged=payload.get('acknowledged')));return
                        if action == 'plan':
                            if type(payload['revision']) is not int:raise ValueError('Se requiere la revisión vigente del documento.')
                            with FinancialBook(path) as book:
                                self.reply(200,book.preview(identifier,expected_revision=payload['revision'],
                                    currency_confirmation=payload.get('currency_confirmation'),password=payload.get('password'),cash_opening_confirmation=payload.get('cash_opening_confirmation'),operation_review=payload.get('operation_review'),fondeadora_investment_review=payload.get('fondeadora_investment_review')))
                            return
                        if action == 'confirm':
                            with FinancialBook(path) as book:
                                self.reply(200, book.confirm(identifier,revision=payload['revision'],plan_hash=payload['plan_hash'],
                                    currency_confirmation=payload.get('currency_confirmation'),password=payload.get('password'),cash_opening_confirmation=payload.get('cash_opening_confirmation'),operation_review=payload.get('operation_review'),fondeadora_investment_review=payload.get('fondeadora_investment_review')))
                            return
                        if action == 'reprocess':
                            result = inbox.reprocess(identifier, expected_revision=payload['revision'],
                                institution=payload.get('institution') or None, password=payload.get('password') or None)
                            self.reply(200, result); return
                        if action == 'review':
                            self.reply(200, inbox.review(identifier, expected_revision=payload['revision'], decision=payload['decision'])); return
                self.reply(404, {'error': 'Ruta no encontrada'})
            except (ValueError, KeyError, TypeError) as error:
                self.reply(400, {'error': str(error) if isinstance(error, ValueError) else 'Solicitud no válida'})
            except Exception:
                self.reply(500, {'error': 'No fue posible procesar el archivo. El original existente se conserva; revisa formato y dependencias.'})

    server = HTTPServer(('127.0.0.1', port), Handler)
    server.timeout = 1
    return server


def main(argv=None):
    parser = argparse.ArgumentParser(description='MIS FINANZAS-IA · aplicación local')
    default = Path(os.environ.get('LOCALAPPDATA') or Path.home())/'MIS-FINANZAS-IA'/'bandeja.sqlite3'
    parser.add_argument('--data', type=Path, default=default)
    parser.add_argument('--port', type=int, default=8766)
    parser.add_argument('--no-browser', action='store_true')
    args = parser.parse_args(argv)
    with make_server(args.data, args.port) as server:
        url = f'http://127.0.0.1:{server.server_port}'
        print('MIS FINANZAS-IA: '+url, flush=True)
        if not args.no_browser:
            import webbrowser
            webbrowser.open(url)
        try: server.serve_forever()
        except KeyboardInterrupt: pass


if __name__ == '__main__': main()

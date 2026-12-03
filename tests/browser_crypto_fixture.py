"""Captura ficticia BingX para probar el registro cripto en navegador."""
from pathlib import Path
import tempfile
from finanzas.app import make_server
from finanzas.intake import Inbox
from tests.test_crypto_images import spot
from tests.test_images import picture,evidence,FixedEngine

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'bandeja.sqlite3'
        lines=spot(**{'Total':'75.00 USDT'});raw=picture(lines)
        with Inbox(path) as inbox:
            inbox.upload(raw,'BingX FICTICIO.png',engine=FixedEngine(evidence(lines)))
            for platform,kind,event in (('BingX','Withdrawal','out-row'),('Pionex','Deposit','in-row'),('Pionex','Deposit','in-pending-row')):
                transfer=[platform,'Type: '+kind,'Transaction ID: platform-'+event,'Event ID: '+event,
                    'TXID: '+'d'*64,'Network: Ethereum','Amount: 10 USDT','Fee: 0.1 USDT',
                    'Time: 2026-01-06 12:00:00','Status: Completed']
                filename=platform+(' TRANSFER PENDIENTE.png' if event=='in-pending-row' else ' TRANSFER FICTICIO.png')
                inbox.upload(picture(transfer),filename,engine=FixedEngine(evidence(transfer)))
            for platform,kind,event in (('BingX','Withdrawal','internal-out'),('Pionex','Deposit','internal-in')):
                transfer=[platform,'Type: '+kind,'Transaction ID: platform-'+event,'Event ID: '+event,
                    'Network: Ethereum','Amount: 5 USDT','Internal reference: REF-INTERNAL-FICTITIOUS',
                    'Time: 2026-01-06 12:00:00','Status: Completed']
                inbox.upload(picture(transfer),platform+' INTERNAL '+event+'.png',engine=FixedEngine(evidence(transfer)))
            for platform,kind,event in (('BingX','Withdrawal','external-fee-out'),('Pionex','Deposit','external-fee-in')):
                transfer=[platform,'Type: '+kind,'Transaction ID: platform-'+event,'Event ID: '+event,
                    'TXID: '+'e'*64,'Network: Ethereum','Amount: 5 USDT','Fee: 0.002 BNB',
                    'Time: 2026-01-06 12:00:00','Status: Completed']
                inbox.upload(picture(transfer),platform+' EXTERNAL '+event+'.png',engine=FixedEngine(evidence(transfer)))
            for platform,kind,event,amount,txid in (
                ('BingX','Withdrawal','tranche-out','10','f'),
                ('Pionex','Deposit','tranche-in-a','4','1'),
                ('Pionex','Deposit','tranche-in-b','6','2'),
                ('Pionex','Deposit','tranche-in-c','6','3')):
                transfer=[platform,'Type: '+kind,'Transaction ID: platform-'+event,'Event ID: '+event,
                    'TXID: '+txid*64,'Network: Ethereum','Amount: '+amount+' USDT','Fee: 0.1 USDT',
                    'Time: 2026-01-06 12:00:00','Status: Completed']
                inbox.upload(picture(transfer),platform+' TRANSFER '+event+'.png',engine=FixedEngine(evidence(transfer)))
        with make_server(path) as server:
            print('TEST_URL=http://127.0.0.1:'+str(server.server_port),flush=True)
            server.serve_forever()

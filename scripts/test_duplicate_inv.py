#!/usr/bin/env python3
"""Run upstream #36893 duplicate-INV regression against patched AZMON, regtest only."""
import json,os,pathlib,sys,time
source=pathlib.Path(os.environ['AZMON_FUNCTIONAL_SOURCE']).resolve()
sys.path.insert(0,str(source/'test/functional'))
from test_framework.messages import MAGIC_BYTES,CInv,MSG_WTX,msg_inv
# AZMON's regtest transport magic differs from upstream Bitcoin's fixture.
MAGIC_BYTES['regtest']=bytes.fromhex('a75a4d4e')
from p2p_tx_download import TxDownloadTest,TestP2PConn

class DuplicateOnly(TxDownloadTest):
    def set_test_params(self):
        self.num_nodes=1
        self.setup_clean_chain=True
        self.extra_args=[['-persistmempool=0','-dnsseed=0','-fixedseeds=0','-discover=0','-listenonion=0']]
    def run_test(self):
        self.generatetodescriptor(self.nodes[0],1,'raw(51)')
        self.test_duplicate_tx_inv()
        node=self.nodes[0];peer=node.add_p2p_connection(TestP2PConn(wtxidrelay=True));samples=[]
        for i in range(6):
            h=0x135790+i;start=node.debug_log_size(encoding='utf-8');beg=time.monotonic()
            peer.send_and_ping(msg_inv([CInv(t=MSG_WTX,h=h)]*50000))
            samples.append(time.monotonic()-beg)
            with open(node.debug_log_path,encoding='utf-8',errors='replace') as f:
                f.seek(start);log=f.read()
            assert log.count(f'got inv: wtx {h:064x}')==1
            assert node.getblockcount()==1
        report={'status':'PASS','scope':'Local regtest real P2P; synthetic duplicate identifiers, not a complete orphan-graph exploit benchmark',
            'checks':['Unmodified upstream duplicate-INV assertions','Six maximum-size 50000-entry INV messages deduplicate to one processing step each','RPC remains responsive after every message'],
            'announcementsOffered':300000,'maxMessageRoundTripSeconds':round(max(samples),6)}
        print(json.dumps(report),flush=True)
        if os.environ.get('AZMON_INV_REPORT'):pathlib.Path(os.environ['AZMON_INV_REPORT']).write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':DuplicateOnly(__file__).main()

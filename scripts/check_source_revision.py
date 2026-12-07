#!/usr/bin/env python3
"""Verify the source backport and its reproduction patch; no deployment inference."""
import hashlib,json,pathlib,subprocess,tempfile
ROOT=pathlib.Path(__file__).resolve().parents[1]
def main():
    manifest=json.loads((ROOT/'SOURCE-REVISION.json').read_text())
    for rel,item in manifest['securityBackport']['files'].items():
        assert hashlib.sha256((ROOT/rel).read_bytes()).hexdigest()==item['afterSHA256'], rel
    vendor=manifest.get('additionalOfficialSourceFiles',{}).get('files',{})
    for rel,item in vendor.items():
        assert hashlib.sha256((ROOT/rel).read_bytes()).hexdigest()==item['sha256'], rel
    # Applying the reverse patch to a disposable copy must recover each exact pre-patch file.
    with tempfile.TemporaryDirectory() as d:
        copy=pathlib.Path(d)
        for rel in manifest['securityBackport']['files']:
            target=copy/rel.removeprefix('core/');target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes((ROOT/rel).read_bytes())
        subprocess.run(['git','-C',str(copy),'apply','--reverse',str(ROOT/'security/duplicate-inv-30.5.patch')],check=True,capture_output=True)
        for rel,item in manifest['securityBackport']['files'].items():
            assert hashlib.sha256((copy/rel.removeprefix('core/')).read_bytes()).hexdigest()==item['beforeSHA256']
    print(json.dumps({'status':'PASS','sourceRevision':manifest['sourceRevision'],'filesChecked':len(manifest['securityBackport']['files'])+len(vendor),'runtimeBinding':'NOT_YET_VERIFIED','scope':'Source and reversible patch checks only; not native build, deployed binary or independent audit'},indent=2))
if __name__=='__main__':main()

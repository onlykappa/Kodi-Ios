import sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'migration/bundled-bootstrap/resources/lib'))
import retired_addons as r


class Rpc:
    def __init__(self,on):self.on=set(on);self.calls=[]
    def __call__(self,method,params):
        self.calls.append((method,params['addonid']))
        if method=='Addons.GetAddonDetails':return {'addon':{'enabled':params['addonid'] in self.on}}
        self.on.discard(params['addonid']);return 'OK'


class Retired(unittest.TestCase):
    def test_switches_off_only_what_is_on_and_only_once(self):
        with tempfile.TemporaryDirectory() as folder:
            rpc=Rpc({'plugin.video.the-loop','plugin.video.thecrew','plugin.video.umbrella'});lines=[]
            self.assertEqual(r.disable_once(rpc,folder,lines.append),'done')
            self.assertEqual(rpc.on,{'plugin.video.umbrella'})                    # nothing else is touched
            self.assertIn('switched off 2',lines[0])
            rpc2=Rpc({'plugin.video.the-loop'})                                     # a person turned it back on later
            self.assertEqual(r.disable_once(rpc2,folder,lines.append),'already done');self.assertEqual(rpc2.calls,[])
    def test_no_folder_and_a_failing_rpc_do_not_raise(self):
        self.assertEqual(r.disable_once(Rpc(()),'',print),'skipped')
        def boom(method,params):raise RuntimeError('x')
        with tempfile.TemporaryDirectory() as folder:self.assertEqual(r.disable_once(boom,folder,lambda t:None),'done')
    def test_never_lists_umbrella_elementum_or_our_own_add_ons(self):
        for keep in ('umbrella','elementum','bootstrap','themoviedb','watch'):self.assertFalse(any(keep in a for a in r.RETIRED))

class Removed(unittest.TestCase):
    def test_removes_only_the_named_add_ons_once_and_asks_for_a_rescan(self):
        import os
        with tempfile.TemporaryDirectory() as root:
            addons=os.path.join(root,'addons');data=os.path.join(root,'data');state=os.path.join(root,'state')
            for name in ('plugin.video.the-loop','plugin.video.thecrew','repository.loop','plugin.video.umbrella','script.module.jetextractors','plugin.video.elementum'):
                os.makedirs(os.path.join(addons,name));open(os.path.join(addons,name,'addon.xml'),'w').close()
            os.makedirs(os.path.join(data,'plugin.video.the-loop'))
            rpc=Rpc(());scans=[];lines=[]
            self.assertEqual(r.remove_once(rpc,state,lines.append,addons,data,lambda:scans.append(1)),'removed')
            self.assertEqual(sorted(os.listdir(addons)),['plugin.video.elementum','plugin.video.umbrella','script.module.jetextractors'])
            self.assertFalse(os.path.exists(os.path.join(data,'plugin.video.the-loop')))
            self.assertEqual((len(scans),'removed 3' in lines[0]),(1,True))
            self.assertEqual(r.remove_once(rpc,state,lines.append,addons,data,lambda:scans.append(1)),'already done');self.assertEqual(len(scans),1)
    def test_nothing_installed_still_marks_it_done_and_never_raises(self):
        with tempfile.TemporaryDirectory() as root:
            def boom(method,params):raise RuntimeError('x')
            self.assertEqual(r.remove_once(boom,root+'/s',lambda t:None,root+'/none',root+'/data'),'removed')
            self.assertEqual(r.remove_once(boom,'',print,root,root),'skipped')
    def test_jet_framework_and_the_other_players_are_never_removed(self):
        for keep in ('jetextractors','umbrella','elementum','bootstrap','themoviedb','kodi.ios'):self.assertFalse(any(keep in a for a in r.RETIRED+r.LEFTOVERS))

if __name__=='__main__':unittest.main()

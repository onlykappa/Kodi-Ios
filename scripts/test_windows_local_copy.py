"""WIN-152: the local disk copy of a Drive title (Windows only store, filled in priority order, read by the proxy)."""
import os,shutil,sys,tempfile,threading,time,unittest
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'migration/windows/service.kodi.windows.bootstrap'))
sys.path.insert(0,str(root/'migration/bundled-bootstrap/resources/lib'))
import local_copy as lc

SIZE=10*(1<<20)+123
DATA=(bytes(range(256))*4096)*11
DATA=DATA[:SIZE]

class Resp:
    def __init__(self,a,b):self.status=206;self.a,self.b=a,b
    def getheader(self,k,d=None):return 'bytes %d-%d/%d'%(self.a,self.b,SIZE) if k=='Content-Range' else d
    def read(self,n=None):return DATA[self.a:self.b+1] if n is None else DATA[self.a:self.a+n]
    def close(self):pass

class Up:
    def __init__(self):self.calls=[]
    def get(self,fid,rng):
        a,b=rng.split('=')[1].split('-');a,b=int(a),min(int(b),SIZE-1);self.calls.append((a,b));return Resp(a,b)

def wait(test,limit=10):
    end=time.time()+limit
    while time.time()<end:
        if test():return True
        time.sleep(0.02)
    return False

class Copy(unittest.TestCase):
    def setUp(self):
        self.dir=tempfile.mkdtemp();self.up=Up();self.logs=[]
        self.shrink=(lc.HEAD,lc.CHUNK,lc.TAIL,lc.MOOF);lc.HEAD,lc.CHUNK,lc.TAIL,lc.MOOF=2<<20,1<<20,1<<20,1<<18
    def tearDown(self):
        lc.HEAD,lc.CHUNK,lc.TAIL,lc.MOOF=self.shrink
        if hasattr(self,'store'):self.store.close()
        shutil.rmtree(self.dir,ignore_errors=True)
    def make(self,**kw):
        self.store=lc.Store(self.dir,self.up,lambda tail,start,total:[],log=self.logs.append,free=kw.pop('free',lambda:1<<40),**kw);return self.store
    def test_the_whole_file_arrives_and_reads_back_exactly(self):
        s=self.make();s.start('F','Film')
        self.assertTrue(wait(lambda:s.size('F') and s.jobs['F'].done()))
        n=s.covered('F',1000,SIZE);self.assertEqual(n,SIZE-1000)
        self.assertEqual(s.read('F',5<<20,4096),DATA[5<<20:(5<<20)+4096])
        self.assertTrue(any('complete' in l for l in self.logs))
    def test_a_miss_moves_that_stretch_to_the_front(self):
        s=self.make(workers=0);s.start('F','Film');wait(lambda:s.size('F'))
        self.assertEqual(s.covered('F',7<<20,8<<20),0)
        self.assertEqual(s.jobs['F'].demand[0][0],7<<20)
    def test_a_copy_is_resumed_after_a_restart(self):
        s=self.make();s.start('F','Film');wait(lambda:'F' in s.jobs and s.jobs['F'].done());s.close();del self.store
        self.up=Up();s2=lc.Store(self.dir,self.up,lambda *a:[],log=self.logs.append,free=lambda:1<<40);self.store=s2
        s2.start('F','Film');wait(lambda:s2.size('F'))
        self.assertTrue(s2.jobs['F'].done());self.assertEqual(self.up.calls,[(0,0)])
    def test_low_disk_space_skips_the_copy(self):
        s=self.make(free=lambda:5<<30);s.start('F','Film');wait(lambda:not s.opening)
        self.assertIsNone(s.size('F'));self.assertTrue(any('no room' in l for l in self.logs))
    def test_the_oldest_copy_not_in_use_goes_when_the_cap_is_full(self):
        old=os.path.join(self.dir,'old.json');open(old,'w').write('{}');open(old[:-5]+'.dat','wb').write(b'x'*SIZE)
        os.utime(old,(1,1))
        s=self.make(cap=SIZE+1000);s.start('F','Film');wait(lambda:s.size('F'))
        self.assertFalse(os.path.exists(old))
    def test_a_copy_in_use_is_never_removed(self):
        s=self.make();s.start('F','Film');wait(lambda:s.size('F'))
        s.cap=1;s2=lc.Job('G','Other',SIZE,self.dir);s.jobs['F'].used=time.time()
        self.assertFalse(s._room(s2,SIZE));self.assertTrue(os.path.exists(s.jobs['F'].data))

class Served(unittest.TestCase):
    def test_the_proxy_sends_the_covered_part_from_disk_then_the_rest_from_drive(self):
        import drive_proxy as dp,io
        class Local:
            def size(s,f):return 100
            def covered(s,f,pos,limit):return max(0,min(limit,40)-pos)
            def read(s,f,pos,n):return b'L'*n
        class Rest(io.BytesIO):
            status=206
        class Self:
            path='/drive/F/x.mp4';sizes={};close_connection=False;wfile=io.BytesIO();heads=[]
            upstream=type('U',(),{'get':lambda s,f,r:Rest(b'D'*60),'log':lambda s,t:None,'drop':lambda s:None})()
            def send_response(s,c):s.heads.append(c)
            def send_header(s,*a):pass
            def end_headers(s):pass
            def _type(s,*a):return 'video/mp4'
            def _stream(s,r):yield r.read()
        dp.LOCAL=Local()
        try:
            me=Self();self.assertTrue(dp.Handler._from_local(me,'F','bytes=0-',0))
            self.assertEqual(me.wfile.getvalue(),b'L'*40+b'D'*60)
            self.assertFalse(dp.Handler._from_local(Self(),'F','bytes=50-60',0))
        finally:dp.LOCAL=None

if __name__=='__main__':unittest.main()

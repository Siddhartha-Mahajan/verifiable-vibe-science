"""Test of the 24 Dec 2026 review's Idea 1 (r = 42 from the dual side) inside the harmonic
theta system of third_party/harmonic_theta.py (1337isnot1337/conway-99, unchanged copy).

The third-party file is not edited. It is read, three small patches are applied in memory
(each must match exactly once), and the result is executed. Patches:
  1. optional  y1 = 0            : no vectors of norm 2 in K (norm-14 fields)
  2. optional  cap on the class-0 norm-4 shell of K (norm-28 fields), point frame:
       lemma3 : at most two coordinates +-2 per vector   (10*n6 <= n3, n9 = 0)
       flat   : all coordinates in {0, +-1}              (n6 = n9 = 0)
     optional  y2max X           : at most X class-0 norm-4 vectors
  3. print y1, the norm-4 count and the class-0 norm-4 count of the model when sat.

Usage: review_test.py --r 42 --degree 10 --families triangle point edge nonedge
                      [--y1zero] [--cap lemma3|flat] [--y2max X]
"""
import sys, os
tp = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'third_party')
src = open(os.path.join(tp, 'harmonic_theta.py')).read()
opts = {'y1zero': False, 'cap': None, 'y2max': None}
argv = []
it = iter(sys.argv[1:])
for a in it:
    if a == '--y1zero': opts['y1zero'] = True
    elif a == '--cap': opts['cap'] = next(it)
    elif a == '--y2max': opts['y2max'] = int(next(it))
    else: argv.append(a)

def patch(s, old, new):
    assert s.count(old) == 1, (s.count(old), old)
    return s.replace(old, new)

src = patch(src, "    S[0],D[0]=modular('scalar',0)\n",
            "    S[0],D[0]=modular('scalar',0)\n    DBG={}\n    if OPTS['y1zero']:s.add(D[0][1]==0)\n")
src = patch(src, "                    us=support(N,14*n if dual else 2*n)\n",
            "                    us=support(N,14*n if dual else 2*n)\n"
            "                    if dual and i==2:\n"
            "                        c0=count.get(0,0)+count.get(3,0)+count.get(6,0)+count.get(9,0);DBG['c0']=c0;DBG['n3']=count.get(3,0);DBG['n6']=count.get(6,0);DBG['n9']=count.get(9,0)\n"
            "                        if OPTS['cap']:s.add(count.get(9,0)==0)\n"
            "                        if OPTS['cap']=='lemma3':s.add(10*count.get(6,0)<=count.get(3,0))\n"
            "                        if OPTS['cap']=='flat':s.add(count.get(6,0)==0)\n"
            "                        if OPTS['y2max'] is not None:s.add(c0<=99*OPTS['y2max'])\n")
src = patch(src, "    result=s.check();print('rank',r,'order',n,'harmonic degree',H,'families',families,result,flush=True)\n",
            "    result=s.check();print('rank',r,'order',n,'harmonic degree',H,'families',families,'opts',OPTS,result,flush=True)\n"
            "    if result==z3.sat:\n"
            "        m=s.model();ev=lambda e:(m.eval(e,model_completion=True).as_decimal(3) if not isinstance(e,int) else e)\n"
            "        print('   model: y1 =',ev(D[0][1]),' K norm-4 total =',ev(D[0][2]),' prism =',ev(prism),end='')\n"
            "        if 'c0' in DBG:print('  class-0 norm-4 count y2(0) =',ev(DBG['c0']/99),' n3 =',ev(DBG['n3']),' n6 =',ev(DBG['n6']),' n9 =',ev(DBG['n9']))\n"
            "        else:print()\n")
sys.path.insert(0, tp); os.chdir(tp)
sys.argv = ['harmonic_theta.py'] + argv
g = {'__name__': '__main__', 'OPTS': opts}
exec(compile(src, 'harmonic_theta_patched', 'exec'), g)

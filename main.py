import json, os, urllib.request
def go(i, d):
 r, f = i // 4, (i % 4) * 2 + (i // 4) % 2
 dr, df = ((1, -1), (1, 1), (-1, -1), (-1, 1))[d]
 r2, f2 = r + dr, f + df
 if not (0 <= r2 < 8 and 0 <= f2 < 8):
  return -1
 return r2 * 4 + (f2 - r2 % 2) // 2

NM = [chr(97 + (i % 4) * 2 + (i // 4) % 2) + str(i // 4 + 1) for i in range(32)]
TT, ND = {}, [0]
MATE = 100000
def dirs(p):
 return (0,1,2,3) if abs(p)==2 else (0,1) if p>0 else (2,3)
def caps(B, q, p, path, out):
 ext = False
 for d in dirs(p):
  mid = go(q, d)
  land = go(mid, d) if mid >= 0 else -1
  if land >= 0:
   v = B[mid]
   if v and (v > 0) != (p > 0) and not B[land]:
    ext = True
    B[q], B[mid], B[land] = 0, 0, p
    if abs(p) == 1 and (land // 4 == 7 if p > 0 else land // 4 == 0):
     out.append(path + (land,))
    else:
     caps(B, land, p, path + (land,), out)
    B[q], B[mid], B[land] = p, v, 0
 if not ext and len(path) > 1:
  out.append(path)
def gen(B, s):
 out, steps = [], []
 for i in range(32):
  p = B[i]
  if p and (p>0)==(s>0):
   caps(B, i, p, (i,), out)
   for d in dirs(p):
    j = go(i, d)
    if j >= 0 and not B[j]:
     steps.append((i, j))
 return (out, True) if out else (steps, False)
def mid(a, b):
 ra, rb = a // 4, b // 4
 mr, mf = (ra + rb) // 2, ((a % 4) * 2 + ra % 2 + (b % 4) * 2 + rb % 2) // 2
 return mr * 4 + (mf - mr % 2) // 2
def apply(B, path):
 B = B[:]
 p = B[path[0]]
 B[path[0]] = 0
 for a, b in zip(path, path[1:]):
  if abs(b//4-a//4)==2:
   B[mid(a, b)] = 0
 if abs(p) == 1 and (path[-1] // 4 == 7 if p > 0 else path[-1] // 4 == 0):
  p = 2 if p > 0 else -2
 B[path[-1]] = p
 return B
def ev(B):
 sc = 0
 for i in range(32):
  p = B[i]
  if p:
   r, f = i // 4, (i % 4) * 2 + (i // 4) % 2
   if abs(p) == 1:
    a = r if p > 0 else 7 - r
    v = 100 + 6 * a + (6 if a == 0 else 8 if a == 6 else 0) + (4 if 2 <= f <= 5 and 3 <= r <= 4 else 0)
   else:
    v = 300
   sc += v if p > 0 else -v
 return sc
def search(B, s, dep, al, be, ncap, ply):
 ND[0] += 1
 if ncap >= 40:
  return 0
 moves, iscap = gen(B, s)
 if not moves:
  return -MATE + ply
 if dep <= 0 and not iscap:
  return s * ev(B)
 key, ttm = None, None
 if dep > 0:
  key = (bytes(x + 2 for x in B), s)
  hit = TT.get(key)
  if hit and hit[0] >= dep:
   val, flag, ttm = hit[1], hit[2], hit[3]
   if flag == 0:
    return val
   if flag == 1:
    al = max(al, val)
   else:
    be = min(be, val)
   if al >= be:
    return val
 def rank(m):
  if m == ttm:
   return (0, 0)
  vic = sum(abs(B[mid(a, b)]) for a, b in zip(m, m[1:]) if abs(b//4-a//4)==2)
  if vic:
   return (1, -vic)
  return (2, 0) if m[-1] // 4 == (7 if s > 0 else 0) else (3, 0)
 moves.sort(key=rank)
 best, bm, a = -10**9, moves[0], al
 for m in moves:
  val = -search(apply(B, m), -s, dep - 1, -be, -a, 0 if iscap else ncap + 1, ply + 1)
  if val > best:
   best, bm = val, m
  if val > a:
   a = val
  if a >= be:
   break
 if dep > 0:
  TT[key] = (dep, best, 2 if best <= al else (1 if best >= be else 0), bm)
 return best
def choose(B, s, ncap):
 TT.clear()
 npieces = sum(1 for p in B if p)
 cap = 10000 if npieces >= 16 else 7000 if npieces >= 10 else 4500
 moves, rootcap = gen(B, s)
 if len(moves) == 1:
  return moves[0]
 ND[0] = 0
 best, dep = moves[0], 1
 while dep <= 40:
  vb, a, cur = -MATE - 1000, -MATE - 1000, best
  for m in moves:
   val = -search(apply(B, m), -s, dep - 1, -MATE - 1000, -a, ncap + (0 if rootcap else 1), 1)
   if val > vb:
    vb, cur = val, m
   if val > a:
    a = val
  best = cur
  if ND[0] > cap or vb > MATE - 1000:
   break
  dep += 1
 return best
def post(url, path, body):
 req = urllib.request.Request(url + path, data=json.dumps(body).encode(), headers={"content-type":"application/json"})
 return json.load(urllib.request.urlopen(req))
url = os.environ["MAKEFUN_ENV_URL"]
while True:
 g = post(url, "/game", {})
 if g["status"] == "done":
  break
 while g["status"] == "your_move":
  f = g["position"].split()
  B = [{"b":1,"B":2,"w":-1,"W":-2}.get(c,0) for c in f[0]]
  text = "".join(NM[i] for i in choose(B, 1 if f[1] == "b" else -1, int(f[2])))
  if text not in g["legal_moves"]:
   text = g["legal_moves"][0]
  g = post(url, "/move", {"game": g["game"], "move": text})

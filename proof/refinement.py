"""A size-independent proof of two-stage, exact origin refinement."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from common import init,run,sha,save_json
if not __debug__: raise RuntimeError('assertions required')


def check():
    init()
    root=Path('work/proof/refinement')
    root.mkdir(parents=True,exist_ok=True)
    src=root/'nested.smt2'
    # Coarse interval [0,Q-1], nested interval [s,s+q-1], observed
    # minimum s+r. A present lane lies at x at or above that minimum.
    # -1 denotes a dead lane. No products of symbolic cardinalities.
    src.write_text("""(set-logic QF_LIA)
(declare-const H Int)
(declare-const Q Int)
(declare-const q Int)
(declare-const s Int)
(declare-const r Int)
(declare-const x Int)
(assert (and (>= H 1) (>= q 1) (>= s 0) (<= (+ s q) Q)
             (>= r 0) (< r q) (>= x (+ s r))))
(define-fun dead () Int (- 1))
(define-fun m () Int (+ s r))
(define-fun coarseCut () Int (+ H Q (- 1)))
(define-fun fineCut () Int (+ H q (- 1)))
(define-fun coarse () Int (ite (>= x coarseCut) dead x))
(define-fun staged () Int (ite (or (= coarse dead) (>= (- coarse s) fineCut)) dead (- coarse s)))
(define-fun direct () Int (ite (>= x (+ s fineCut)) dead (- x s)))
; Refute a lost minimum, premature exclusion, inaccurate retained lane or mismatch.
(push)
(assert (or (>= m coarseCut) (>= r fineCut)
            (and (= coarse dead) (< (- x m) H))
            (and (= direct dead) (< (- x m) H))
            (and (distinct staged dead) (distinct (+ staged s) x))
            (distinct staged direct)))
(check-sat)
(pop)
; One less at the coarse cut can discard the fine minimum's surviving rival.
(push)
(assert (and (= H 10) (= Q 4) (= q 1) (= s 3) (= r 0)
             (= x 12) (>= x (- coarseCut 1)) (distinct direct dead)))
(check-sat)
(pop)
""")
    log=root/'z3.log'
    sec=run(['z3',src],log)
    assert log.read_text().split()==['unsat','sat']
    def normalize(values,H,Q):
        F=(min(v for v in values if v is not None)//Q)*Q
        return [x-F if x is not None and x-F<H+Q-1 else None for x in values]
    # The finite check uses absolute, unshifted origins and literal floor.
    cases=0
    for h in (1,2,7,10,11,30):
        for Q in (1,2,3,4,6,8,9,12,16,32):
            for q in range(1,Q+1):
                if Q%q:continue
                for start in range(3*Q):
                    v=list(range(start,start+h+Q+1))+[None]
                    assert normalize(normalize(v,h,Q),h,q)==normalize(v,h,q)
                    cases+=len(v)
    z=[3,13]
    left=normalize(normalize(z,10,3),10,2)
    right=normalize(z,10,2)
    assert left==[0,10] and right==[1,None]
    data=dict(status='PASS',query=sha(src),checker=sha(__file__),seconds=sec,nested='UNSAT',
        premature_cut='SAT',finite_lane_checks=cases,non_nested=dict(z=z,staged=left,direct=right))
    save_json('results/proof/refinement.json',data)
    print(data,flush=True)


if __name__=='__main__':check()

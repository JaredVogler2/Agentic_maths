# F03 — exact qutrit obstruction from the Gell-Mann triple

Take the traceless Hermitian qutrit matrices
A1 = diag(1,-1,0),
A2 = [[0,1,0],[1,0,0],[0,0,0]],
A3 = [[0,-i,0],[i,0,0],[0,0,0]].

For x=(a,b,c), the three zero conditions are:
|a|^2-|b|^2=0,
2 Re(conj(a)b)=0,
2 Im(conj(a)b)=0.

The last two imply conj(a)b=0. Combined with |a|=|b|, this forces a=b=0. Therefore every common-zero ray is exactly span{e3}.

Hence cone{|x><x| : all three expectations zero} = { t |e3><e3| : t>=0 }, which does not contain I_3.

Therefore no complete rank-one POVM (orthogonal or overcomplete) simultaneously hollowizes this triple.

This is an exact analytic infeasibility certificate, not a numerical counterexample.

Interpretation: the three operators are the Pauli x,y,z generators embedded in the upper 2x2 block of a qutrit. They are pairwise noncommuting and their joint zero-expectation set collapses to the spectator level.

Minimality within the unrestricted matrix problem:
- one traceless Hermitian matrix is hollowizable (Fillmore-type theorem);
- every pair of traceless Hermitian matrices is simultaneously unitarily hollowizable in the complex case (Damm-Fassbender 2020);
- this explicit triple is not hollowizable even by a general rank-one POVM.
Thus operator-count 3 is minimal for failure of arbitrary traceless-Hermitian simultaneous hollowization.

CAUTION: this does NOT yet establish a new quantum-metrology counterexample. Yang-Imai-Pezze's operators are state/model-derived and may satisfy additional structural identities. The next gate is realizability: determine whether this Gell-Mann triple can occur as the traceless operator family associated with a faithful multiparameter estimation model under their theorem.

# D-coordinate next proof step

With Q=sum_i e_i s_i and D=ES-Q, total autocatalytic intensity is Q=ES-D.

Exact eventwise identities already proved:
- E inflow in compartment i: Delta D=S-s_i.
- S birth in i: Delta D=E-e_i.
- fragmentation: Delta D equals daughter cross-pairs >=0.
- coagulation: Delta D is minus merged cross-pairs <=0.

This suggests replacing uncontrolled Q by ES-D in a Lyapunov function that rewards dispersion D. Candidate family:
V = C + E + S + alpha*ES - beta*D + coercive corrections,
equivalently C+E+S+(alpha-beta)ES+beta Q.
The sign constraints are delicate: fragmentation increases D while coagulation decreases it, so a single linear D term cannot make both transitions favorable. The next ansatz should use a bounded ratio/normalization such as Q/(1+C) or D/(1+C), because coagulation and fragmentation also change C in opposite directions. This couples distribution and compartment count and may neutralize both event types.

No generator inequality claimed until exact rates and kernel scope are inserted.

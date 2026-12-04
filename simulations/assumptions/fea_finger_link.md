# FEA assumptions: proximal finger link (simulations/scripts/fea_finger_link.py)

**Type:** 2-D linear-elastic plane stress, constant-strain triangles, assembled and solved with scikit-fem. It was
actually run (results in `simulations/results/`). It is a simplified 2-D model, not a 3-D analysis and not a test.

| Item | Value | Basis |
|---|---|---|
| Geometry | link side profile (x-z), pin holes, pad slot, rounded ends | from `armlib/cadparts.py` (FINGER) |
| Thickness | 12 mm; 5.4 mm in the clevis slot region at the top | CAD |
| Material | E = 2800 MPa, nu = 0.35, linear, isotropic | printed PLA, typical in-plane value (ASSUMED) |
| Allowable | 20 MPa | printed PLA in-plane UTS about 35-50 MPa, derated for voids, creep and layer adhesion |
| Support | base-pin hole boundary nodes fixed | conservative (a real pin allows rotation) |
| Loads | pad contact 5 N (4× the predicted 1.3 N), distal pin reaction 3 N, tendon compression 12 N | analysis + margin |
| Mesh | about 3.6 k nodes, 0.35 mm spacing | convergence not formally studied |
| Neglected | tendon channel (a 1.8 mm hole along the link), 3-D effects, contact, layer anisotropy | |

**Result:** peak von Mises about 2 MPa, safety factor about 10 against 20 MPa. The finger link is not
strength-critical. Its stiffness and the pin holes' wear matter more than strength.

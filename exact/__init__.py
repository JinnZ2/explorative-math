"""exact -- numbers kept exact, no floats. CC0. Co-authored. Stdlib only.

  ZPhi   a + b*phi with a, b Fractions; phi^2 = phi + 1
  Cyc5   u + v*w with u, v ZPhi and w^2 = -(2 + phi): the plane, exactly,
         for anything built on fifth roots of unity (pentagon, Penrose)
  corkscrew  a double rotation of R^4 by multiples of 36 degrees, with exact
         return steps; the exact 5-cell
  volume exact 4-volume from tetrahedral facets; the unit 5-cell in sqrt(5) forms
  cyclo  the field Q(zeta_N) for any N: Fractions modulo the cyclotomic
         polynomial; cos(2 pi k / N) exact, Galois maps, coordinates in a basis
  fold   reflect a point set into the wedge of its mirrors, with
         multiplicities; exact equality, no tolerance
  clifford  Cl(3,0) with int / Fraction components: the geometric product,
         reverse, grade involution, and the commuting subalgebras closed
         under the product
"""
from .zphi import ZPhi, PHI, ONE, ZERO  # noqa: F401
from .cyc5 import Cyc5, ZETA, W, cross, dot, norm2  # noqa: F401
from . import inflation  # noqa: F401,E402
from . import fold  # noqa: F401,E402
from . import complement  # noqa: F401,E402
from . import corkscrew  # noqa: F401,E402
from . import volume  # noqa: F401,E402
from . import clifford  # noqa: F401,E402

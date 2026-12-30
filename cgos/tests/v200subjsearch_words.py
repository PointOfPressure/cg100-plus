"""V200SUBJSEARCH: words a student types in a subject's own search, from the headings of AQA's specifications and the wording of its papers, and
the page or form that answers them: it is among the first three rows. {subject: (SIM_APP, keys to its list, settings, [(words, name, ...)])}"""
WORDS = {
'biology': ('biology', '', {}, [
    ('magnification', 'Magnification'), ('eyepiece graticule', 'Eyepiece Graticule'), ('mitotic index', 'Mitotic Index'),
    ('water potential', 'Water Potential'), ('osmosis', 'Osmosis: Mass Change'), ('surface area to volume ratio', 'Surface Area: Volume'),
    ('cardiac output', 'Cardiac Output'), ('stroke volume', 'Cardiac Output'), ('species diversity', 'Index of Diversity'),
    ('hardy weinberg', 'Hardy-Weinberg'), ('allele frequency', 'Allele Frequencies'), ('mark release recapture', 'Mark and Recapture'),
    ('quadrat', 'Quadrats, Density'), ('net primary production', 'Production: NPP=GPP-R'), ('respiratory quotient', 'Respiratory Quotient'),
    ('chi squared', 'Chi\xe5\xc2: Ratio', 'Chi\xe5\xc2: Table'), ('spearman', "Spearman's Rank"), ('serial dilution', 'Serial Dilution'),
    ('light intensity', 'Light, Inverse Square'), ('codon', 'DNA to Amino Acids')]),
'chemistry': ('chemistry', '', {}, [
    ('empirical formula', 'Empirical Formula'), ('percentage yield', 'Reacting Mass, Yield'), ('atom economy', 'Atom Economy'),
    ('ideal gas equation', 'Ideal Gas pV=nRT'), ('titration', 'Titration'), ('concentration of a solution', 'Moles', 'Dilution', 'Titration'),
    ('relative atomic mass', 'Relative Atomic Mass'), ('time of flight mass spectrometer', 'Time of Flight'), ('calorimetry', 'Calorimetry q=mc\xe5\x43T'),
    ('enthalpy of formation', 'Hess: Formation Data'), ('bond enthalpy', 'Bond Enthalpies'), ('born haber', 'Born-Haber Cycle'),
    ('gibbs free energy', 'Gibbs Free Energy'), ('entropy', 'Entropy Change'), ('rate equation', 'Rate Equation'), ('activation energy', 'Arrhenius Equation', 'Arrhenius: Two k', 'ln k Graph: Gradient'),
    ('equilibrium constant', 'Kc', 'Kp'), ('buffer solution', 'Buffer'), ('electrode potential', 'Cell EMF', 'Cell from Half-Cells'), ('infrared spectrum', 'Infrared Table')]),
'physics': ('physics', '', {}, [
    ('specific charge', 'Specific Charge'), ('photoelectric effect', 'Photoelectric Effect'), ('work function', 'Photoelectric Effect'),
    ('diffraction grating', 'Diffraction Grating'), ('refractive index', 'Refraction, Critical', 'Speed in a Material'), ('projectile', 'Projectile Motion'),
    ('conservation of momentum', 'Momentum, Collisions'), ('young modulus', 'Young Modulus'), ('resistivity', 'Resistivity'),
    ('potential divider', 'Potential Divider'), ('internal resistance', 'EMF, Internal R', 'EMF: Two Readings'), ('centripetal force', 'Circular Motion'),
    ('simple harmonic motion', 'SHM'), ('specific heat capacity', 'Heating, Melting'), ('gravitational potential', 'Gravity: Force, g, V'),
    ('capacitor', 'Capacitor: Q, V, E'), ('magnetic flux linkage', 'Flux and Linkage'), ('half life', 'Half-Life and Decay'),
    ('binding energy', 'Binding Energy'), ('percentage uncertainty', '% Uncertainty')]),
'gcse': ('gcse', '', {'SIM_SUBJ': 'maths,gcse'}, [
    ('compound interest', 'Repeated % Change'), ('reverse percentage', 'Percentage Change'), ('simultaneous equations', 'Two Equations'),
    ('factorise', 'Factorise'), ('nth term', 'nth Term of a Sequence'), ('standard form', 'Standard Form'), ('recurring decimal', 'Recurring Decimal'),
    ('lowest common multiple', 'HCF and LCM, Primes'), ('pythagoras', 'Right-Angled Triangle'), ('cosine rule', 'Sine Rule'),
    ('volume of a cone', 'Cone'), ('circle theorem', 'Circle Theorems', 'Circle Theorem Angle'), ('bearing', 'Bearings'), ('bounds', 'Bounds of a Formula', 'Error Interval'),
    ('tree diagram', 'Tree Diagram'), ('box plot', 'Box Plot'), ('cumulative frequency', 'Cumulative Frequency'), ('similar shapes', 'Similar Shapes'),
    ('speed distance time', 'Speed, Distance, Time'), ('line of best fit', 'Scatter Graphs')]),
'computing': ('computing', '', {}, [
    ('hexadecimal', 'Binary, Denary, Hex'), ('twos complement', 'Binary, Denary, Hex', 'Binary +, -, \xa9'), ('floating point', 'Floating Point'),
    ('truth table', 'Truth Table'), ('de morgan', 'Simplify', 'Adders, Flip-Flop, Laws'), ('trace table', 'Pseudocode', 'Assembly Language'),
    ('merge sort', 'Sort a List'), ('binary search', 'Search a List'), ('dijkstra', 'Graphs, Dijkstra'), ('tree traversal', 'Trees'),
    ('reverse polish', 'Reverse Polish (RPN)'), ('time complexity', 'Big-O, Complexity'), ('collision', 'Hash Table'), ('turing machine', 'Turing Machine'),
    ('subnet mask', 'IP Address, Subnet'), ('fetch execute cycle', 'Processor'), ('polymorphism', 'Programming, OOP'), ('normalisation', 'Databases'),
    ('packet switching', 'Networks, Internet'), ('asymmetric encryption', 'Security, Encryption')]),
'discrete': ('os', '0 ' + ' '.join('POW COS MUL SQRT 6 SQUARE DIV SQUARE DOT POW SQUARE SQRT COS MUL COS 9 8'.split()) + ' OK', {}, [
    ('minimum spanning tree', 'Minimum Spanning Tree'), ('kruskal', 'Minimum Spanning Tree'), ('prim', 'Minimum Spanning Tree'),
    ('chinese postman', 'Route Inspection'), ('travelling salesperson', 'Travelling Salesperson'), ('nearest neighbour', 'Travelling Salesperson'),
    ('shortest path', 'Least Distance: Dijkstra'), ('maximum flow', 'Maximum Flow'), ('cut', 'Value of a Cut'), ('critical path', 'Critical Path'),
    ('float', 'Critical Path'), ('resource histogram', 'Workers, Histogram'), ('linear programming', 'Graphical Method', 'Simplex Algorithm'),
    ('simplex', 'Simplex Algorithm', 'Read a Tableau'), ('zero sum game', 'Zero-Sum Game'), ('pay off matrix', 'Zero-Sum Game', 'Expected Pay-off'),
    ('mixed strategy', 'Zero-Sum Game', 'Game as LP, Simplex'), ('eulerian', 'Properties of a Graph'), ('isomorphic', 'Isomorphic Graphs'), ('planar', 'Properties of a Graph', "Euler's Formula, v-e+f=2")]),
'formulae': ('os', 'HOME OK CATALOG FRAC', {}, [
    ('sine rule', 'A-level: Must Know'), ('cosine rule', 'A-level: Must Know'), ('binomial expansion', 'A-level: Booklet'), ('arithmetic series', 'A-level: Booklet'),
    ('small angle', 'A-level: Booklet'), ('trapezium rule', 'A-level: Booklet'), ('newton raphson', 'A-level: Booklet'), ('first principles', 'A-level: Booklet'),
    ('laws of logarithms', 'A-level: Must Know'), ('indices', 'A-level: Must Know'), ('quadratic', 'A-level: Must Know', 'GCSE: Formulae'), ('compound interest', 'GCSE: Formulae'),
    ('radians', 'A-level: Must Know', 'A-level: Booklet'), ('friction', 'A-level: Must Know'), ('constant acceleration', 'A-level: Booklet'), ('standard deviation', 'A-level: Booklet'),
    ('pythagoras', 'A-level: Must Know', 'GCSE: Formulae'), ('unit circle', 'Unit Circle'), ('exact values', 'Exact Values'), ('volume of a prism', 'GCSE: Formulae', 'A-level: Must Know')]),
'statistics help': ('os', 'HOME OK CATALOG FRAC UP EXE', {'SIM_SUBJ': 'maths=edexcel', 'SIM_BOARD': '1'}, [
    ('heathrow', 'Large Data Set'), ('beaufort', 'Large Data Set'), ('extrapolation', 'Statistics in Words'), ('correlation', 'Statistics in Words'), ('gust', 'Large Data Set'), ('oktas', 'Large Data Set'), ('pressure', 'Large Data Set'), ('leuchars', 'Large Data Set'),
    ('jacksonville', 'Large Data Set'), ('trace', 'Large Data Set'), ('rainfall', 'Large Data Set'), ('sunshine', 'Large Data Set'), ('binomial model', 'Statistics in Words'), ('normal model', 'Statistics in Words'),
    ('independent trials', 'Statistics in Words'), ('outside the data', 'Statistics in Words'), ('consistent', 'Statistics in Words'), ('gradient', 'Statistics in Words'), ('suitable', 'Statistics in Words'),
    ('daily mean', 'Large Data Set')]),
}

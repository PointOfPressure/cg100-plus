"""Physics' cases for scitest.py, written as sci_chem_cases.py's. A value that isn't in a mark scheme is worked here from its
own arithmetic, a(...): never from the form. paper=: a real AQA part, with the mark scheme's value."""
from math import pi, sin, cos, tan, asin, atan, sqrt, exp, log, log10, radians as R, degrees as D
SUBJECT = 'Physics'
OPTIONS = True                                  # scitest checks that every option of every choice is used here
CASES = []
def a(x, sf, u=''): return ('%.*e %s' % (sf - 1, x, u)).strip()
def c(form, vals, want, **more): CASES.append((form, vals, want, {k: v for k, v in more.items() if v is not None}))
def p(paper, form, vals, want, **more): CASES.append((form, vals, want, dict(more, paper=paper)))
h, C, e, G, eps, g = 6.63e-34, 3e8, 1.6e-19, 6.67e-11, 8.85e-12, 9.81
Me, Mp, Ma, Mn = 9.11e-31, 1.673e-27, 6.64e-27, 1.675e-27

# --- Measurements
c('% Uncertainty', 'Value=24.0; Uncertainty=0.5; Accepted=25.0', {'Percentage uncertainty': a(100*.5/24, 2, '%'), 'Percentage difference': a(4, 2, '%')}, zero='Value', miss='Value=24.0', bad='Value=24; Uncertainty=-1')
c('Mean of Readings', '', {'Mean': '0.38', 'Uncertainty (\xb1)': '0.02', 'Percentage uncertainty': '5.3 %'}, table=[['0.36'], ['0.38'], ['0.40']], miss=[['0.36']])
c('Mean of Readings', 'Resolution=0.1', {'Mean': '12.3', 'Uncertainty (\xb1)': '0.1'}, table=[['12.3'], ['12.3'], ['12.3']])
p('J20-3A 1.4', 'Mean of Readings', 'Use=All but', {'Mean': '0.221', 'Percentage uncertainty': '1.8 %'}, table=[['0.217'], ['0.247'], ['0.225'], ['0.223'], ['0.218'], ['0.224']], work=['0.247 is left out'])
p('J22-3A 3.2', 'Mean of Readings', '', {'Mean': '33.8', 'Percentage uncertainty': '2.4 %'}, table=[['34.5'], ['34.2'], ['32.9'], ['33.4'], ['34.0']])
p('J19-3A 2.3', 'Combine Uncertainties', '', {'Percentage uncertainty': '19.8 %'}, table=[['', '', '2.9', '4'], ['', '', '6.4', '-1'], ['', '', '1.8', '-1']], miss=[['', '', '', '2']], bad=[['5', '-1', '', '']], zero=[['0', '1', '', '']])
p('J22-3A 3.3', 'Combine Uncertainties', 'Number=0.785398', {'Percentage uncertainty': '7.55 %'}, table=[['33.8', '0.8', '', '2'], ['71', '2', '', '']])        # 2*2.37+2.82
c('Combine Uncertainties', 'The values=added', {'Result': '15.0', 'Uncertainty (\xb1)': '0.3', 'Percentage uncertainty': '2 %'}, table=[['20.0', '0.1', '', ''], ['5.0', '0.2', '', '-1']])
c('Gradient of a Graph', 'x of point 1=1.0; y of point 1=2.0; x of point 2=5.0; y of point 2=14.0; Worst=3.2', {'Gradient': '3.0', 'Intercept on y': '-1.0', "Gradient's uncertainty": '0.2', 'Percentage uncertainty': '6.7 %'}, miss='x of point 1=1', bad='x of point 1=1; y of point 1=2; x of point 2=1; y of point 2=4')

# --- Particles and quantum
c('Specific Charge', 'Protons=26; Nucleons=56', {'Specific charge': a(26*e/(56*1.67e-27), 3, 'C kg-1')}, zero='Protons', miss='Protons=26', bad='Protons=60; Nucleons=56')
p('J22-P1 10', 'Specific Charge', 'Protons=6; Nucleons=13', {'Specific charge': '4.42e7 C kg-1'})
c('Specific Charge', 'It is=an ion; Charge of ion=2; Nucleons=24', {'Specific charge': a(2*e/(24*1.67e-27), 3, 'C kg-1')})
c('Specific Charge', 'It is=another; Charge=3.2e-19; Mass=6.64e-27', {'Specific charge': a(3.2e-19/6.64e-27, 2, 'C kg-1')}, unit='It is=another; Charge=2.0 e; Mass=6.64e-24 g')
p('J20-P1 10', 'Nuclide After Decays', 'Nucleons=232; Protons=90; Alphas=1; Beta minus=2', {'Nucleons A': '228', 'Protons Z': '90'}, miss='Nucleons=232', bad='Nucleons=2; Protons=1; Alphas=3', zero='Protons=0; Nucleons=0; Alphas=1')
c('Nuclide After Decays', 'Nucleons=238; Protons=92; Nucleons A at end=206; Protons Z at end=82', {'Alphas emitted': '8', 'Beta minus emitted': '6'}, bad='Nucleons=238; Protons=92; Nucleons A at end=207; Protons Z at end=82')
p('J19-P1 11', 'Photons', 'Frequency=1.5e15', {'Photon momentum': '3.3e-27 kg m s-1'}, unit='Frequency=1.5e6 GHz', zero='Frequency', miss='', bad='Frequency=-1')
c('Photons', 'Wavelength=633 nm; Power=1.5 mW', {'Photon energy': a(h*C/633e-9, 3, 'J'), 'Photons per second': a(1.5e-3*633e-9/h/C, 2, 's-1')})
p('J19-P1 10', 'Photoelectric Effect', 'Frequency=2.0e15; Work=4.6e-19 J', {'Maximum KE': '8.7e-19 J'}, unit='Frequency=2.0e6 GHz; Work=2.875 eV', zero='Frequency', miss='Photocurrent=', bad='Frequency=-1; Work=2')
c('Photoelectric Effect', 'Wavelength=250 nm; Work=2.30', {'Stopping potential': a(h*C/250e-9/e-2.3, 3, 'V'), 'Maximum speed': a(sqrt(2*(h*C/250e-9-2.3*e)/Me), 3, 'm s-1')})
c('Photoelectric Effect', 'Wavelength=700 nm; Work=2.30', {'Photoelectrons': 'none'}, work=['less than'])
p('J22-P1 1.4', 'Photons', 'Wavelength=580; Photon energy= eV', {'Photon energy': '2.14 eV'})
c('Energy Levels', 'Higher=-1.51; Lower=-3.40', {'Energy of the photon': '1.89 eV', 'Wavelength': a(h*C/(1.89*e)*1e9, 3, 'nm')}, unit='Higher=-2.416e-19 J; Lower=-5.44e-19 J', miss='Higher=-1.51', bad='Higher=-3.40; Lower=-1.51', zero='Higher=0; Lower=0')
c('de Broglie Wavelength', 'Accelerated=2500', {'Speed': a(sqrt(2*e*2500/Me), 3, 'm s-1'), 'de Broglie wavelength': a(h/sqrt(2*Me*e*2500), 3, 'm')}, unit='Accelerated=2.50 kV', zero='Accelerated', miss='', bad='Speed=4e8')
p('J19-3BD 3.2', 'de Broglie Wavelength', 'Accelerated=3500; de Broglie= nm', {'de Broglie wavelength': '0.0208 nm'})
p('J20-3BD 3.3', 'de Broglie Wavelength', 'Kinetic=1.5 eV; de Broglie= nm', {'de Broglie wavelength': '1.0 nm'})
p('J22-P1 17', 'de Broglie Wavelength', 'Particle=Proton; Speed=8.00e5', {'de Broglie wavelength': a(h/Mp/8e5, 3, 'm')})
c('de Broglie Wavelength', 'Particle=Neutron; de Broglie=0.100 nm', {'Speed': a(h/Mn/1e-10, 3, 'm s-1')}, bad='Particle=Neutron; Speed=5e8')
c('de Broglie Wavelength', 'Particle=Alpha; Accelerated=1000', {'Kinetic energy': '3.20e-16 J', 'Speed': a(sqrt(2*3.2e-16/Ma), 3, 'm s-1')})
c('de Broglie Wavelength', 'Particle=Another; Mass=0.050; Speed=20', {'de Broglie wavelength': a(h/1.0, 2, 'm')})
c('Annihilation, Pairs', '', {'Energy of a photon': '0.511 MeV', 'Its wavelength': a(h*C/(.510999*1.6e-13), 3, 'm')}, zero='Rest=0', miss='Rest=', bad='Rest=-1')
c('Annihilation, Pairs', 'It is=Pair; Rest=938.257', {'Energy of a photon': '1876.514 MeV'})

# --- Waves
c('Wave Speed and Phase', 'Wave speed=340; Frequency=512; Points=0.166', {'Wavelength': a(340/512, 3, 'm'), 'Phase difference': a(360*.166*512/340, 3, '\xb0')}, unit='Wave speed=0.340 km s-1; Frequency=0.512 kHz; Points=16.6 cm', zero='Frequency', miss='Wave speed=340', bad='Wave speed=340; Frequency=-5')
p('J22-P1 18', 'Wave Speed and Phase', 'Wave speed=330; Frequency=660; Points=0.25; Period= ms', {'Phase difference': '180 \xb0', 'Period': '1.52 ms'})
c('Stationary Waves', 'Harmonic=2; Length=0.80; Mass hung=0.50; Mass per=1.6 g m-1', {'Wavelength': '0.80 m', 'Tension': '4.9 N', 'Frequency': a(sqrt(.5*g/1.6e-3)/.8, 2, 'Hz')}, unit='Harmonic=2; Length=80 cm; Mass hung=500 g; Mass per=0.0016 kg m-1', zero='Length', miss='Mass of the string=1', bad='Harmonic=1.5; Length=0.8; Wave speed=3')
p('J22-P1 20', 'Double Slit', 'Wavelength=520 nm; Slits=1.5; Width=3.5 cm; How many=10; Slit= m', {'Slit separation': '2.2e-4 m'}, unit='Wavelength=5.2e-7 m; Slits=1500 mm; Fringe=3.5 mm; Slit= m', zero='Wavelength', miss='Slits=5', bad='Wavelength=520; Slits=1.5; Fringe=-1')
p('J20-P1 3.3', 'Two Sources: Path', 'Between=0.30; Straight=2.25; Along=0.95; Wavelengths=1; Frequency=2960', {'Path difference': '0.12 m', 'Wave speed': '340 m s-1'}, unit='Between=30 cm; Straight=225 cm; Along=95 cm; Wavelengths=1; Frequency=2.960 kHz', zero='Between', miss='Between=0.3; Straight=2.25', bad='Between=0.3; Straight=-2; Along=1')
p('J19-P1 3.3', 'Diffraction Grating', 'Lines=500; Wavelength=650', {'Angle from the middle': '19.0 \xb0'}, unit='Lines=500000 m-1; Wavelength=6.50e-7 m', zero='Lines', miss='Wavelength=500', bad='Lines=500; Wavelength=650; Order=4')
p('J20-P1 19', 'Diffraction Grating', 'Lines=450; Order=2; Between=44', {'Wavelength': '420 nm'}, work=['Hand: 416'][:0])
p('J22-P1 21', 'Diffraction Grating', 'Find=how; Slit spacing=2.5e-6; Wavelength=580', {'Highest order': '4', 'Maxima in all': '9'}, miss='Find=how; Wavelength=580')
c('Refraction, Critical', 'n of where=1.00; n of the other=1.52; Angle of incidence=40.0', {'Angle of refraction': a(D(asin(sin(R(40))/1.52)), 3, '\xb0')}, unit='n of where=1.00; n of the other=1.52; Angle of incidence=0.698132 rad', miss='Angle of incidence=40', bad='n of where=1.5; Angle of incidence=95', zero='n of where')
p('J19-P1 2.3', 'Refraction, Critical', 'Find=Critical; n of where=1.52', {'Critical angle': '41.1 \xb0'}, bad='Find=Critical; n of where=1.33; n of the other=1.52')
c('Refraction, Critical', 'n of where=1.52; Angle of incidence=45.0', {'The ray': 'is totally reflected', 'Critical angle': '41.1 \xb0'}, work=['total internal'])
c('Refraction, Critical', 'n of where=1; Angle of incidence=30.0; Angle of refraction=19.5', {'n of the other side': a(.5/sin(R(19.5)), 3)}, bad='n of where=1; Angle of incidence=20; Angle of refraction=40')
c('Speed in a Material', 'Refractive=1.50; Wavelength in air=600; Length=2000', {'Speed in it': '2.00e8 m s-1', 'Wavelength in it': '400 nm', 'Time through it': '1.00e-5 s'}, unit='Refractive=1.50; Wavelength in air=6.00e-7 m; Length=2.000 km', zero='Refractive', miss='Length=5', bad='Refractive=0.8')

# --- Mechanics
c('Components', 'Size=50.0; Angle=30.0', {'Along direction 1': '43.3', 'At 90\xb0 to it': '25.0'}, unit='Size=50.0; Angle=0.523599 rad', zero='Size', miss='Size=50', bad='Size=50; Angle=120')
c('Components', 'Find=The resultant; Along=3.00; At 90=4.00', {'Size (force, velocity)': '5.00', 'Angle to direction 1': '53.1 \xb0'})
p('J22-P1 22', 'Components', 'Size=150; Angle=60', {'Along direction 1': '75'})
p('J22-P2 4.6', 'Components', 'Find=The resultant; Along=1.8e13; At 90=6.4e12', {'Size (force, velocity)': '1.9e13'})
c('Resultant of Forces', '', {'Resultant': '5.00', 'Its direction': '143 \xb0'}, table=[['3.00', '90'], ['4.00', '180']], miss=[['3', '90']], bad=[['3', ''], ['4', '10']], zero=[['0', '90']])
c('Resultant of Forces', '', {'Resultant': '0: they balance'}, work=['act at one point'], table=[['5', '0'], ['5', '120'], ['5', '240']])
p('J22-P1 3.4', 'Moments', '', {'Moment': '8.1 N m'}, table=[['R', '41', '0.95', '12']], miss=[['R', '41', '', '']], bad=[['R', '41', '-1', '']], zero=[['R', '4', '2', '0']])
c('Moments', 'Distances=cm', {'Distance': '30 cm'}, table=[['R', '4.0', '15', ''], ['P', '2.0', '', '']])
c('Moments', 'Distances=mm', {'Force': '12 N'}, table=[['R', '6.0', '200', ''], ['P', '', '100', '90']])
c('Moments', '', {'Resultant moment': '1.0 N m', 'It turns': 'clockwise'}, table=[['R', '6.0', '0.50', ''], ['P', '4.0', '0.50', '']])
c('Constant Acceleration', 'Displacement=20.0; Initial=0; Acceleration=9.81', {'Final velocity v': a(sqrt(2*20*g), 3, 'm s-1'), 'Time t': a(sqrt(40/g), 3, 's')}, unit='Displacement=2000 cm; Initial=0 km h-1; Acceleration=9.81', zero='Displacement=0; Initial=0; Acceleration=0', miss='Displacement=20', bad='Displacement=20; Initial=5; Acceleration=-9.81')
c('Constant Acceleration', 'Displacement=10.0; Initial=20.0; Acceleration=-9.81', {'1st time': a((20-sqrt(400-196.2))/g, 3, 's'), '2nd time': a((20+sqrt(400-196.2))/g, 3, 's'), '1st time: v': '14.3 m s-1', '2nd time: v': '-14.3 m s-1'})
c('Constant Acceleration', 'Initial=0; Final=30.0; Time=12.0; Mass=800', {'Average acceleration': '2.50 m s-2', 'Displacement s': '180 m', 'Average force': '2000 N'})
p('J20-P1 4.3', 'Constant Acceleration', 'Initial=31; Final=0; Mass=1200; Resultant=-6800', {'Displacement s': '85 m', 'Acceleration a': '-5.67 m s-2'})
p('J19-P1 5.4', 'Constant Acceleration', 'Initial=10.6; Final=0; Displacement=1.5', {'Acceleration a': '-37 m s-2'})
p('J22-P1 23', 'Constant Acceleration', 'Initial=0; Time=1.2; Acceleration=9.81', {'Displacement s': '7.1 m'})
p('J20-P1 21', 'Constant Acceleration', 'Initial=0; Time=0.20; Acceleration=9.81', {'Displacement s': '0.20 m'})
p('J19-P1 4.3', 'Projectile Motion', 'Launched=horiz; Launch speed=18; Height=7.5', {'Range (horizontal)': '22 m', 'Time till it lands': '1.2 s'}, unit='Launched=horiz; Launch speed=64.8 km h-1; Height=750 cm', zero='Height', miss='Launch speed=18; Range=20', bad='Launched=horiz; Launch speed=18; Height=-7')
c('Projectile Motion', 'Launched=at an angle; Launch speed=20.0; Angle=30.0', {'Range (horizontal)': a(400*sin(R(60))/g, 3, 'm'), 'Greatest height': a(100/2/g, 3, 'm'), 'Time till it lands': a(20/g, 3, 's'), 'Speed when it lands': '20.0 m s-1'}, bad='Launched=at an angle; Launch speed=20; Angle=95')
c('Projectile Motion', 'Launched=at an angle; Launch speed=20.0; Range=30.0', {'Angle (low)': a(D(asin(30*g/400))/2, 3, '\xb0'), 'or angle (high)': a(90-D(asin(30*g/400))/2, 3, '\xb0')}, bad='Launched=at an angle; Launch speed=20; Range=50')
c('Projectile Motion', 'Launched=at an angle; Launch speed=15.0; Angle=40.0; Launch above=20.0', {'Time till it lands': a((15*sin(R(40))+sqrt((15*sin(R(40)))**2+40*g))/g, 3, 's'), 'Speed when it lands': a(sqrt(225+40*g), 3, 'm s-1')})
p('J22-P1 24', "Newton's Second Law", 'It moves=on the level; Friction=1100; Mass=1300; Acceleration=2.3', {'Pull, thrust or lift': '4100 N'}, unit='It moves=on the level; Friction=1.100 kN; Mass=1300000 g; Acceleration=2.3', zero='Mass', miss='Mass=1300', bad='Mass=-5; Acceleration=2')
c("Newton's Second Law", 'It moves=up (; Mass=70.0; Acceleration=1.50', {'Pull, thrust or lift': a(70*11.31, 3, 'N')})
c("Newton's Second Law", 'It moves=down; The pull=against; Mass=70.0; Acceleration=1.50', {'Pull, thrust or lift': a(70*8.31, 3, 'N')})
c("Newton's Second Law", "It moves=up a slope; Mass=5.00; Slope=30.0; Friction=6.00; Pull=50.0", {'Acceleration': a(44/5-g/2, 3, 'm s-2')})
c('Momentum, Collisions', 'Mass 1=2.0; Velocity 1 before=3.0; Mass 2=1.0; Velocity 2 before=0; Velocity 1 after=1.0', {'Velocity 2 after': '4.0 m s-1', 'Kinetic energy lost': '0 J'}, unit='Mass 1=2000 g; Velocity 1 before=3.0; Mass 2=1000 g; Velocity 2 before=0; Velocity 1 after=1.0', zero='Mass 1', miss='Mass 1=2; Velocity 1 before=3', bad='Mass 1=2; Velocity 1 before=3; Mass 2=-1; Velocity 2 before=0; Velocity 1 after=1')
p('J20-P1 22', 'Momentum, Collisions', 'After=move; Mass 1=0.0050; Velocity 1 before=200; Mass 2=0.0950; Velocity 2 before=0', {'Velocity after': '10 m s-1'})
p('J20-P1 22 (2nd step)', 'Energy Conservation', 'Speed at start=10; Speed at end=0', {'Height it goes down': '-5.1 m'}, unit='Speed at start=36 km h-1; Speed at end=0', miss='Speed at start=10', zero='Speed at start=0', bad='Speed at start=-1; Speed at end=0')
p('J22-P1 26', 'Impulse and Force', 'Speeds=from; Mass=0.058; Dropped=1.8; Bounces=1.1', {'Change of momentum': '0.61 N s'}, unit='Speeds=from; Mass=58 g; Dropped=180 cm; Bounces=110 cm', zero='Mass', miss='Speeds=from; Mass=0.058', bad='Speeds=from; Mass=-1; Dropped=1; Bounces=1')
c('Impulse and Force', 'Mass=0.160; Velocity before=30.0; Velocity after=-20.0; Time=5.00 ms', {'Change of momentum': '-8.00 N s', 'Average force': '-1600 N'})
p('J19-P1 5.1', 'Kinetic Energy', 'Mass=1500; Speed=110 km h-1; Angle=20', {'Kinetic energy': '7.0e5 J', 'Momentum along it': '4.3e4 kg m s-1'}, unit='Mass=1500000 g; Speed=30.5556; Angle=0.349066 rad', zero='Mass', miss='Mass=1500', bad='Mass=-1; Speed=3')
c('Energy Conservation', 'Mass=2.00; Height=5.00; Speed at start=0; Speed at end=8.00', {'Work against friction': a(2*g*5-64, 3, 'J')})
c('Energy Conservation', 'Height=5.00; Speed at start=3.00', {'Speed at end': a(sqrt(9+10*g), 3, 'm s-1')}, bad='Height=-5; Speed at start=3')
c('Work and Efficiency', 'Mass=12.0; Distance=3.00; Time=4.00; Power put=150', {'Useful power': a(12*g*3/4, 3, 'W'), 'Efficiency': a(12*g*300/4/150, 3, '%')}, unit='Mass=12000 g; Distance=300 cm; Time=4000 ms; Power put=0.150 kW', zero='Mass', miss='Efficiency=12', bad='Force=10; Distance=2; Energy put=5')
c('Work and Efficiency', 'Force=200; Angle=60.0; Speed=2.00', {'Useful power': '200 W'})

# --- Materials
p('J22-P1 3.1', 'Density', 'Shape=cylinder; Diameter=4.8 cm; Length=0.23; Weight=35', {'Density': '8600 kg m-3'}, unit='Shape=cylinder; Diameter=48 mm; Length=23 cm; Weight=0.035 kN', zero='Diameter', miss='Shape=cylinder; Diameter=4.8', bad='Shape=cylinder; Diameter=-4; Length=1; Mass=1')
c('Density', 'Volume=2.50 cm3; Mass=19.6 g', {'Density': '7840 kg m-3'})
c('Density', 'Shape=sphere; Diameter=2.00 cm; Density=7800', {'Mass': a(7800*pi*.02**3/6, 3, 'kg')})
c('Density', 'Shape=cuboid; Length=0.100; Width=0.0500; Thickness=0.0200; Density=2700', {'Mass': '0.270 kg'})
c('Pressure', 'Force=500; Area=0.0200', {'Pressure': '2.50e4 Pa'}, unit='Force=0.500 kN; Area=200 cm2', zero='Area', miss='Force=500', bad='Force=-5; Area=2')
c('Pressure', 'Pressure of=a depth; Density=1000; Depth=5.00', {'Pressure': '4.91e4 Pa'})
c("Springs: Hooke's Law", 'Mass=0.500; Length at first=0.200; Length stretched=0.350', {'Stiffness k': a(.5*g/.15, 3, 'N m-1'), 'Energy stored': a(.5*g*.075, 3, 'J')}, unit='Mass=500 g; Length at first=20.0 cm; Length stretched=35.0 cm', zero='Mass', miss='Extension=0.5', bad='Mass=0.5; Length at first=0.4; Length stretched=0.3')
c("Springs: Hooke's Law", 'Springs=equal, in series; Stiffness=30.0; Force=6.00', {'Stiffness k': '15.0 N m-1', 'Extension': '0.400 m'})
c("Springs: Hooke's Law", 'Springs=equal, in parallel; How many=3; Stiffness=30.0; Force=9.00', {'Stiffness k': '90.0 N m-1', 'Extension': '0.100 m'})
c('Young Modulus', 'Diameter=0.400; Force=50.0; Length=2.00; Extension=4.00', {'Stress': a(50/(pi*4e-8), 3, 'Pa'), 'Strain': '0.00200', 'Young modulus': a(50/(pi*4e-8)/.002, 3, 'Pa'), 'Energy stored': '0.100 J'}, unit='Diameter=4.00e-4 m; Force=0.0500 kN; Length=200 cm; Extension=0.400 cm', zero='Diameter', miss='Extension=1', bad='Diameter=0.4; Force=50; Length=2; Extension=-1')

# --- Electricity
p('J22-P1 4.1', 'Current, V, R, Power', 'Voltage=6.2; Power=4.5', {'Resistance': '8.5 ohm'}, unit='Voltage=6200 mV; Power=0.0045 kW', zero='Voltage', miss='Voltage=6', bad='Voltage=6; Power=-2')
p('J20-P1 5.1', 'Current, V, R, Power', 'Voltage=12; Power=1.5', {'Resistance': '96 ohm'})
p('J22-P1 29', 'Current, V, R, Power', 'Current=1.5 mA; Time=120', {'Electrons (or ions)': a(1.5e-3*120/e, 2)})
c('Current, V, R, Power', 'Power=2000; Time=3.00 h; Energy= kW h', {'Energy': '6.00 kW h'})
p('J22-P1 4.3', 'Resistivity', 'Diameter=0.19; Length=5.0; Resistance=9.0', {'Resistivity': '5.1e-8 ohm m'}, unit='Diameter=1.9e-4 m; Length=500 cm; Resistance=0.0090 kohm', zero='Diameter', miss='Resistivity=1', bad='Diameter=-0.19; Length=5; Resistance=9')
p('J20-P1 5.3', 'Resistivity', 'Diameter=0.19; Length=2.8; Resistivity=4.9e-7', {'Resistance': '48 ohm'})
c('Resistivity', 'Cross=2.00e-8; Gradient=25.0', {'Resistivity': '5.00e-7 ohm m'})
p('J20-P1 5.2', 'Resistors Together', 'They are=parallel; Voltage=12', {'Total resistance': '32 ohm', 'Total current': '0.38 A'}, table=[['96'], ['96'], ['96']], miss=[['96']], bad=[['-5'], ['5']], zero=[['0'], ['5']])
p('J20-P1 5.4', 'Resistors Together', 'Voltage=12', {'Total resistance': '125 ohm', 'Total current': '0.096 A'}, table=[['46'], ['46'], ['100/3']], acc=0)
p('J22-P1 30', 'Resistors Together', 'They are=parallel', {'Total resistance': '6.7 ohm'}, table=[['20'], ['10']])
c('Resistors Together', 'Voltage=12', {'Total resistance': '1164 ohm', 'Total current': '0.010 A'}, table=[['301'], ['425'], ['438']])
c('Resistors Together', 'Voltage=12', {'Total resistance': '403 ohm'}, table=[['295'], ['100'], ['8.49']])
c('Resistors Together', 'Total= kohm; Voltage=12', {'Total resistance': '1.164 kohm'}, table=[['301'], ['425'], ['438']])
c('First Law, W=pDV', 'Work done=450; Energy in=1.2 kJ', {'Rise of internal energy': '750 J'})
c('First Law, W=pDV', 'Energy in=850; Rise=1.1 kJ', {'Work done by the gas': '-250 J'})
c('First Law, W=pDV', 'Energy in=26; Work done=20', {'Rise of internal energy': '6 J'})
c('Heat Engine, COP', 'QH=1.2 MJ or MW; QC=850 kJ or kW', {'Work W': '3.5x105 J or W'})
c('Resistors Together', 'They are=parallel; Total=40.0', {'The other resistor': '120 ohm'}, table=[['60.0']], bad=[['30']])
c('Potential Divider', 'Supply=12.0; Other=2.00 kohm; Output across=1.00 kohm', {'Output voltage': '4.00 V', 'Current': '0.00400 A'}, unit='Supply=12000 mV; Other=2000 ohm; Output across=1000 ohm', zero='Supply', miss='Supply=12', bad='Supply=12; Output voltage=13; Other=100')
c('Potential Divider', 'Supply=9.00; Output voltage=2.00; Other=700', {'Output across R2': '200 ohm'})
p('J19-P1 24', 'Potential Divider', 'Supply=20; Output voltage=2.0; Output across=4.0 kohm; Other= kohm', {'Other resistor R1': '36 kohm'})
p('J22-P1 4.2', 'EMF, Internal R', 'Terminal=6.2; Current=1.24; Internal=2.5', {'Emf': '9.3 V'}, unit='Terminal=6200 mV; Current=1240 mA; Internal=2.5', zero='Current', miss='Terminal=6.2', bad='Emf=5; Terminal=6; Current=1')
c('EMF, Internal R', 'Cells=equal, in series; How many=4; Emf of=1.50; Resistance in=0.500; External=10.0', {'Current': '0.500 A', 'Terminal pd': '5.00 V'})
c('EMF, Internal R', 'Cells=equal, in parallel; How many=2; Emf of=1.50; Resistance in=0.500; External=1.25', {'Current': '1.00 A', 'Lost volts': '0.250 V'})
c('EMF: Two Readings', 'Terminal pd, 1st=1.40; Current, 1st=0.200; Terminal pd, 2nd=1.20; Current, 2nd=0.600', {'Internal resistance': '0.500 ohm', 'Emf': '1.50 V'}, unit='Terminal pd, 1st=1400 mV; Current, 1st=200 mA; Terminal pd, 2nd=1200 mV; Current, 2nd=600 mA', miss='Terminal pd, 1st=1.4', zero='Terminal pd, 1st=0; Current, 1st=0', bad='Terminal pd, 1st=1.4; Current, 1st=0.2; Terminal pd, 2nd=1.2; Current, 2nd=0.2')
p('J19-3BE 1.4', 'Resistor for an LED', 'Supply=9; LED=2.1; Series=684; Current= mA', {'Current': '10 mA'}, unit='Supply=9000 mV; LED=2100 mV; Series=0.684 kohm; Current= mA', zero='Series', miss='Supply=9', bad='Supply=2; LED=2.1; Series=700')

# --- Circular motion, SHM
p('J22-P1 5.3', 'Circular Motion', 'Radius=0.25; Angular=1.8; Mass=0.12', {'Centripetal force': '0.097 N', 'Time for one circle': '3.5 s'}, unit='Radius=25 cm; Angular=17.18873 rev min-1; Mass=120 g', zero='Radius', miss='Radius=0.25', bad='Radius=-1; Speed=3')
p('J22-P2 10', 'Circular Motion', 'Time for=27 days', {'Angular speed': '2.7e-6 rad s-1'})
p('J20-P1 4.5', 'Banked, Vertical', 'Radius=200; Angle=5.0', {'Speed': '13 m s-1'}, unit='Radius=0.200 km; Angle=0.0872665 rad', zero='Radius', miss='Radius=200', bad='Radius=200; Angle=95')
c('Banked, Vertical', 'It is=a mass; Radius=0.500; Angle=30.0; Mass=0.200', {'Speed': a(sqrt(.5*g*tan(R(30))), 3, 'm s-1'), 'Tension or reaction': a(.2*g/cos(R(30)), 3, 'N')})
c('Banked, Vertical', 'It is=top; Speed=5.00; Radius=2.00; Mass=0.500', {'Tension or reaction': '1.35 N'}, bad='It is=top; Speed=2; Radius=2; Mass=1')
c('Banked, Vertical', 'It is=bottom; Speed=5.00; Radius=2.00; Mass=0.500', {'Tension or reaction': a(.5*(12.5+g), 3, 'N')})
c('Banked, Vertical', 'It is=over; Radius=30.0; Tension=0', {'Speed': a(sqrt(30*g), 3, 'm s-1')}, bad='It is=over; Speed=30; Radius=30; Mass=1000')
p('J22-P1 31', 'SHM', 'Amplitude=12 mm; Period=1.4; Maximum speed= mm s-1', {'Maximum speed': '54 mm s-1'}, unit='Amplitude=1.2 cm; Period=1400 ms; Maximum speed= mm s-1', zero='Amplitude', miss='Amplitude=1', bad='Amplitude=1; Period=1; Displacement=2')
c('SHM', 'Amplitude=0.0500; Frequency=2.00; Time=0.100; Mass=0.200', {'Displacement': a(.05*cos(.4*pi), 3, 'm'), 'Speed there': a(.05*4*pi*sin(.4*pi), 3, 'm s-1'), 'Acceleration there': a(-16*pi**2*.05*cos(.4*pi), 3, 'm s-2'), 'Total energy': a(.1*(.2*pi)**2, 3, 'J')})
p('J22-P1 5.5', 'Pendulum and Spring', 'Period=2.50', {'Length of pendulum': '1.55 m'}, unit='Period=2500 ms', zero='Period', miss='', bad='Length=-1')
p('J20-P1 25', 'Pendulum and Spring', 'It is=a mass; Mass=0.90; Stiffness=80', {'Frequency': '1.5 Hz'})

# --- Thermal
p('J22-P2 1.1', 'Heating, Melting', 'Mass=1.2; Specific=450; Temperature at start=20; Temperature at end=125; Power=2100', {'Time': '27 s'}, unit='Mass=1200 g; Specific=0.450 kJ kg-1 K-1; Temperature at start=293 K; Temperature at end=398 K; Power=2.100 kW', zero='Mass', miss='Mass=1.2; Specific=450', bad='Mass=-1; Specific=4200; or change=5')
p('J22-P2 1.2', 'Heating, Melting', 'It=does both; Specific heat=4200; Temperature at start=20; Temperature at end=100; Specific latent=2.3e6; Power=2100; Mass each= g min-1', {'Mass each second': '48 g min-1'})
c('Heating, Melting', 'It=changes state; Mass=0.500; Specific=3.34e5', {'Energy': '1.67e5 J'})
p('J20-P2 1.5', 'Heating, Melting', 'Mass=0.25; or change=82; Power=35; Time=3.6 min', {'Specific heat capacity': '370 J kg-1 K-1'})
c('Mixing Hot and Cold', 'Mass, hotter=0.500; Heat capacity, hotter=390; Temperature, hotter=100; Mass, colder=1.00; Heat capacity, colder=4200; Temperature, colder=20.0', {'Final temperature': a((195*100+4200*20)/4395, 3, '\xb0C')}, zero='Mass, hotter', miss='Mass, hotter=0.5', bad='Mass, hotter=0.5; Heat capacity, hotter=390; Temperature, hotter=20; Mass, colder=1; Heat capacity, colder=4200; Temperature, colder=80', unit='Mass, hotter=500 g; Heat capacity, hotter=0.390 kJ kg-1 K-1; Temperature, hotter=373 K; Mass, colder=1000 g; Heat capacity, colder=4.200 kJ kg-1 K-1; Temperature, colder=293 K')
p('J19-P2 2.3', 'Speed of Molecules', 'Temperature=310; Molar=0.040', {'rms speed': '440 m s-1'}, unit='Temperature=37 \xb0C; Molar=40 g mol-1', zero='Temperature', miss='Pressure=4', bad='Temperature=-5; Molar=0.04')
p('J22-P2 2.3', 'Speed of Molecules', 'Pressure=220 kPa; Volume=0.35; Mean=6.7e-21', {'Moles': '29 mol', 'Temperature': '324 K'})
c('Ideal Gas', 'Pressure=1.01e5 Pa; Volume=0.0240; Temperature=20 \xb0C; Molar=28.0 g mol-1', {'Moles': a(1.01e5*.024/8.31/293, 3, 'mol'), 'Density': a(1.01e5*.028/8.31/293, 3, 'kg m-3')}, unit='Pressure=101 kPa; Volume=24.0 dm3; Temperature=293; Molar=0.0280', zero='Volume', miss='Pressure=1e5 Pa', bad='Pressure=1e5 Pa; Volume=1; Temperature=-5')
p('J20-P2 7', 'Gas Before and After', 'Pressure before=1.0; Volume before=4.0; Temperature before=300; Pressure after=7.0; Volume after=1.0', {'Temperature after': '530 K'}, zero='Volume before', miss='Pressure before=1', bad='Pressure before=1; Volume before=-4; Temperature before=300; Pressure after=7; Volume after=1', unit='Pressure before=1.0 kPa; Volume before=4.0e3 dm3; Temperature before=27 \xb0C; Pressure after=7.0 kPa; Volume after=1.0e3 dm3')
c('Gas Before and After', 'The same=temperature; Pressure before=100 kPa; Volume before=6.00; Volume after=2.00', {'Pressure after': '3.00e5 Pa'})
c('Gas Before and After', 'The same=pressure; Volume before=2.00; Temperature before=300; Temperature after=450', {'Volume after': '3.00 m3'})
c('Gas Before and After', 'The same=volume; Pressure before=100 kPa; Temperature before=300; Temperature after=360; Pressure after= kPa', {'Pressure after': '120 kPa'})

# --- Fields
c('Gravity: Force, g, V', 'Planet=the Earth', {'Field strength g': a(G*5.97e24/6.37e6**2, 3, 'N kg-1'), 'Escape velocity': a(sqrt(2*G*5.97e24/6.37e6), 3, 'm s-1')}, miss='Planet=another', zero='Its mass=0; Distance=5', bad='Its mass=-3; Distance=5', unit='Its mass=1.00000 Earths; Its radius=6370 km; Height=0')
c('Gravity: Force, g, V', 'Planet=the Sun; Distance=1.50e11; Mass=5.97e24 kg', {'Force on it': a(G*1.99e30*5.97e24/2.25e22, 3, 'N')})
p('J22-P2 4.3', 'Gravity: Force, g, V', 'Its mass=2.0e20; Field=0.40', {'Distance from centre': '1.8e5 m'})
p('J22-P2 4.6 (1st step)', 'Gravity: Force, g, V', 'Its mass=3.0e30; Distance=1.5e11; Mass there=2.0e20', {'Force on it': a(G*6e50/2.25e22, 2, 'N')})
c('Moving in a Field', 'Mass in=5.97e24; Distance at start=6.37e6; Distance at end=1.27e7; Mass moved=1000', {'Change of potential': a(G*5.97e24*(1/6.37e6-1/1.27e7), 3, 'J kg-1'), 'Work done on it': a(1000*G*5.97e24*(1/6.37e6-1/1.27e7), 3, 'J')}, unit='Mass in=1.00000 Earths; Distance at start=6370 km; Distance at end=12700 km; Mass moved=1000', zero='Mass in', miss='Mass in=5e24', bad='Mass in=5e24; Distance at start=-1; Distance at end=2')
c('Moving in a Field', 'The field=gravity, V; Potential at start=-60.0; Potential at end=-20.0; Mass moved=5.00', {'Work done on it': '200 J'})
c('Moving in a Field', 'The field=electric, a; Charge in=2.00 nC; Distance at start=0.500; Distance at end=0.200; Charge moved=1.00 nC', {'Work done on it': a(1e-9*2e-9/(4*pi*eps)*3, 3, 'J')})
p('J20-P2 17', 'Moving in a Field', 'The field=electric, V; Potential at start=0; Potential at end=500; Charge moved=2.0e-4 C', {'Work done on it': '0.10 J'})
p('J19-P2 15', 'Moving in a Field', 'The field=electric, V; Work=1.5 mJ; Charge moved=30 \xb5C', {'Change of potential': '50 V'})
p('J19-P2 9', 'Circular Motion', 'Time for=24 h', {'Angular speed': '7.3e-5 rad s-1'})
c('Orbits, Satellites', 'Planet=the Earth; Period=24.0 h', {'Radius of the orbit': a((G*5.97e24*86400**2/4/pi**2)**(1/3), 3, 'm'), 'Height above surface': a((G*5.97e24*86400**2/4/pi**2)**(1/3)-6.37e6, 3, 'm')}, unit='Planet=the Earth; Period=1.00 days', zero='Period', miss='Planet=the Earth', bad='Planet=the Earth; Radius=5000 km')
c('Orbits, Satellites', 'Planet=the Sun; Radius=1.00 AU; Period= years', {'Period': a(2*pi*sqrt(1.5e11**3/G/1.99e30)/31557600, 3, 'years')})
c('Orbits, Satellites', 'Its mass=6.42e23; Radius=9.38e6; Mass in=1.07e16', {'Speed': a(sqrt(G*6.42e23/9.38e6), 3, 'm s-1'), 'Its total energy': a(-G*6.42e23*1.07e16/2/9.38e6, 3, 'J')})
p('J20-P2 2.3', 'Orbits, Satellites', 'Radius=1.29e8; Period=1.41 days', {'Its mass': '8.56e25 kg'})
p('J20-P2 2.2', 'Two Orbits Compared', 'Period of 1=1.41; Orbit radius of 1=1.29e8; Period of 2=4.14', {'Orbit radius of 2': '2.65e8 m'}, unit='Period of 1=33.84 h; Orbit radius of 1=1.29e5 km; Period of 2=99.36 h', zero='Period of 1', miss='Period of 1=1.41', bad='Period of 1=1.41; Orbit radius of 1=-1; Period of 2=4')
c('Zero Field Point', 'Mass or charge 1=4.0; Mass or charge 2=1.0; Distance=0.30', {'Distance from 1': '0.20 m', 'Distance from 2': '0.10 m'}, zero='Mass or charge 1', miss='Mass or charge 1=4', bad='Mass or charge 1=4; Mass or charge 2=-1; Distance=1')
c('Zero Field Point', 'Find=the potential; Mass or charge 1=4.0; Mass or charge 2=-6.0; Distance=100', {'Distance from 1': '40 m'}, bad='Find=the potential; Mass or charge 1=4; Mass or charge 2=6; Distance=1')
p('J19-P2 4.1', 'Point Charges', 'Charge 1=52; Distance=0.020', {'Potential of charge 1': '2.3e4 V'}, zero='Charge 1', miss='Charge 1=52', bad='Charge 1=52; Distance=-1', unit='Charge 1=0.052 \xb5C; Distance=20 mm')
p('J19-P2 4.4', 'Point Charges', 'Charge 1=52; Charge 2=52; Distance=0.080', {'Force': '3.8e-3 N'})
c('Point Charges', 'Charge 1=-2.00; Charge 2=5.00; Distance=0.100', {'Force': a(-1e-17/(4*pi*eps*.01), 3, 'N'), 'Potential energy': a(-1e-17/(4*pi*eps*.1), 3, 'J')}, work=['attract'])
p('J20-P2 5.4', 'Closest Approach', 'Protons in nucleus=79; Closest=5.5e-14; Its mass=6.8e-27 kg', {'Its speed, far away': '1.4e7 m s-1'}, unit='Protons in nucleus=79; Closest=55 fm; Its mass=6.8e-24 g', zero='Closest', miss='Protons in nucleus=79', bad='Protons in nucleus=79.5; Closest=5e-14')
c('Uniform Field', 'Voltage=2000; Plates=0.0500', {'Field strength': '4.00e4 V m-1', 'Force on it': '6.40e-15 N', 'Speed from rest': a(sqrt(2*e*2000/Me), 3, 'm s-1')}, unit='Voltage=2.000 kV; Plates=5.00 cm', zero='Plates', miss='Plates=5', bad='Voltage=300 kV')
c('Uniform Field', 'Particle=Proton; Field=1000', {'Its acceleration': a(e*1000/Mp, 3, 'm s-2')})
c('Uniform Field', 'Particle=Alpha; Voltage=5000; Energy= keV', {'Energy gained': '10.0 keV'})
c('Uniform Field', 'Particle=Another; Charge=3.0 e; Mass=1.0e-15; Field=2.0e4', {'Force on it': '9.6e-15 N'})
c('Deflected by Plates', 'Speed=2.00e7; Length=5.00; Voltage=100; Plates=2.00', {'Sideways distance': a(.5*e*5000/Me*(.05/2e7)**2, 3, 'm'), 'Angle it turns': a(D(atan(e*5000/Me*.05/4e14)), 3, '\xb0')}, unit='Speed=20000 km s-1; Length=50.0 mm; Voltage=0.100 kV; Plates=20.0 mm', zero='Speed', miss='Speed=2e7', bad='Speed=4e8; Length=5; Field=100')
c('Deflected by Plates', 'Particle=Proton; Speed=1.00e6; Length=10.0; Field=5.00e4', {'Sideways distance': a(.5*e*5e4/Mp*1e-14, 3, 'm')})
c('Deflected by Plates', 'Particle=Alpha; Speed=1.00e6; Length=10.0; Field=5.00e4', {'Sideways distance': a(e*5e4/Ma*1e-14, 3, 'm')})
c('Deflected by Plates', 'Particle=Another; Mass=2.00e-26; Charge=1.00 e; Speed=1.00e5; Length=10.0; Field=1000', {'Sideways distance': a(.5*1.6e-16/2e-26*1e-12, 3, 'm')})

# --- Capacitors
p('J20-P2 19', 'Capacitor: Q, V, E', 'Constant=10 \xb5A; charges=100 ms; Voltage=5.0 kV; Capacitance= F', {'Capacitance': '2.0e-10 F'}, unit='Constant=0.010 mA; charges=0.100 s; Voltage=5000; Capacitance= F', zero='Voltage', miss='Voltage=5', bad='Voltage=5; Capacitance=-2')
p('J19-P2 20', 'Capacitor: Q, V, E', 'Capacitance=1.0; Constant=10 \xb5A; charges=20', {'Energy stored': '0.020 J'})
p('J22-P2 17', 'Capacitor: Q, V, E', 'Capacitance=0.40; Voltage=4.0; charges=1.25e-4', {'Constant current': '0.013 A'})
p('J20-P2 22', 'Capacitor: Q, V, E', 'Capacitance=10; Energy=4.5 mJ', {'Voltage': '30 V'})
c('Plate Capacitor', 'Area=0.0200; Plates apart=1.00; Relative=2.50; Voltage=12.0', {'Capacitance': a(.02*eps*2500, 3, 'F'), 'Charge': a(.02*eps*2500*12, 3, 'C')}, unit='Area=200 cm2; Plates apart=0.100 cm; Relative=2.50; Voltage=12000 mV', zero='Plates apart', miss='Area=2', bad='Area=2; Plates apart=-1')
c('Plate Capacitor', 'Plates=square; Side=0.100; Plates apart=1.00', {'Capacitance': a(eps*10, 3, 'F')})
c('Plate Capacitor', 'Plates=circular; Diameter=0.200; Plates apart=2.00', {'Capacitance': a(eps*pi*.01/.002, 3, 'F')})
c('Capacitor Discharge', 'Resistance=100 kohm; Capacitance=47.0; Voltage at start=9.00; Time=5.00', {'Time constant': '4.70 s', 'Voltage then': a(9*exp(-5/4.7), 3, 'V'), 'Time to halve': a(4.7*log(2), 3, 's')}, unit='Resistance=0.100 Mohm; Capacitance=0.0470 mF; Voltage at start=9000 mV; Time=5000 ms', zero='Resistance', miss='Resistance=100', bad='Resistance=100; Capacitance=47; Voltage at start=9; Voltage then=10')
c('Capacitor Discharge', 'It is=charging; Resistance=10.0 kohm; Capacitance=220; Supply=6.00; Voltage then=4.00', {'Time': a(2.2*log(3), 3, 's')})
p('J19-P2 21', 'Capacitor Discharge', 'Resistance=25; Capacitance=1.0; Charge at start=15 \xb5C', {'Current at start': '0.60 A'})

# --- Magnetic fields
p('J22-P2 22', 'Force on a Wire', 'Length=0.25; Current=3.0; Mass=3.0e-3', {'Flux density': '0.039 T'}, unit='Length=25 cm; Current=3000 mA; Mass=3.0 g', zero='Current', miss='Current=3', bad='Flux=1; Current=3; Length=1; Angle=120')
p('J19-P2 24', 'Force on a Wire', 'Length=0.50; Force=1.0; Flux=1.5', {'Current': '1.3 A'})
c('Force on a Wire', 'Flux=0.200; Current=5.00; Length=0.300; Angle=30.0; Turns=20', {'Force': '3.00 N'})
p('J20-P2 3.4', 'Charge in a Field', 'Particle=Another; Mass=1.0e-26; Charge=1 e; Speed=1.5e5; Flux=0.12', {'Radius of its circle': '0.078 m', 'Diameter of it': '0.16 m'}, unit='Particle=Another; Mass=1.0e-23 g; Charge=1 e; Speed=150 km s-1; Flux=120 mT', zero='Speed', miss='Force=5', bad='Speed=5e8; Flux=1')
c('Charge in a Field', 'Accelerated=500; Flux=2.00 mT', {'Radius of its circle': a(Me*sqrt(1000*e/Me)/(2e-3*e), 3, 'm')})
c('Charge in a Field', 'Particle=Proton; Flux=1.20', {'Cyclotron frequency': a(1.2*e/2/pi/Mp, 3, 'Hz'), 'Time for one circle': a(2*pi*Mp/1.2/e, 3, 's')})
c('Charge in a Field', 'Particle=Alpha; Flux=0.500; Radius=0.400; Kinetic= MeV', {'Speed': a(.5*3.2e-19*.4/Ma, 3, 'm s-1'), 'Kinetic energy': a(.5*Ma*(.5*3.2e-19*.4/Ma)**2/1.6e-13, 3, 'MeV')})
p('J20-P2 3.2', 'Velocity Selector', 'Speed=1.5e5; Magnetic=0.12', {'Electric field': '1.8e4 V m-1'}, unit='Speed=150 km s-1; Magnetic=120 mT', zero='Magnetic', miss='Magnetic=1', bad='Electric=5e9; Magnetic=1')
c('Velocity Selector', 'Voltage=300; Plates=0.0200; Magnetic=0.0100', {'Speed that goes straight': '1.50e6 m s-1'})
p('J19-P2 5.1', 'Flux and Linkage', 'Flux density=2.5e-2; Area=5.0e-4; Flux linkage=1.5e-3', {'Number of turns': '120'}, zero='Area', miss='Area=1', bad='Flux density=1; Area=1; Angle=120', unit='Flux density=25 mT; Area=5.0 cm2; Flux linkage=1.5 mWb turns')
p('J19-P2 5.2', 'Flux and Linkage', 'Flux density=2.5e-2; Area=5.0e-4; Number=120; Angle=30', {'Flux linkage': '0.0013 Wb turns'})
c('Induced EMF', 'Number=200; Area=1.50e-3; Flux density at start=0.400; Flux density at end=0; Time=0.0200; Resistance=3.00', {'Change of flux': '6.00e-4 Wb', 'Induced emf': '6.00 V', 'Induced current': '2.00 A'}, unit='Number=200; Area=15.0 cm2; Flux density at start=400 mT; Flux density at end=0; Time=20.0 ms; Resistance=3.00', zero='Time', miss='Time=2', bad='Number=200; Area=-1; Flux density at start=1; Flux density at end=0; Time=1')
c('Induced EMF', 'The emf=a wire; Flux=5.00e-5; Length=30.0; Its speed=250', {'Induced emf': '0.375 V'})
c('Rotating Coil', 'Flux density=0.300; Area=0.0100; Number=50; Frequency=50.0; Time from=1.00 ms', {'Peak emf': a(.15*100*pi, 3, 'V'), 'rms emf': a(.15*100*pi/sqrt(2), 3, 'V'), 'Emf then': a(.15*100*pi*sin(.1*pi), 3, 'V'), 'Flux linkage then': a(.15*cos(.1*pi), 3, 'Wb turns')}, unit='Flux density=300 mT; Area=100 cm2; Number=50; Frequency=0.0500 kHz; Time from=0.00100 s', zero='Frequency', miss='Area=1', bad='Flux density=-1; Area=1; Number=5; Frequency=5')
c('AC: rms, Oscilloscope', 'rms voltage=230; Resistance=50.0', {'Peak voltage': a(230*sqrt(2), 3, 'V'), 'Mean power': '1060 W'}, unit='rms voltage=0.230 kV; Resistance=0.0500 kohm', zero='Resistance', miss='Resistance=5', bad='rms voltage=-5')
p('J19-P2 29', 'AC: rms, Oscilloscope', 'Peak, in=1; Volts per=10; One cycle=2; Time base=5', {'rms voltage': '7.1 V', 'Frequency': '100 Hz'})
c('Transformer', 'Primary turns=1200; Secondary turns=60; Primary voltage=230; Primary current=0.150; Secondary current=2.70', {'Secondary voltage': '11.5 V', 'Efficiency': '90.0 %'}, unit='Primary turns=1200; Secondary turns=60; Primary voltage=0.230 kV; Primary current=150 mA; Secondary current=2.70', zero='Primary turns', miss='Primary turns=100', bad='Primary voltage=10; Primary current=1; Secondary voltage=20; Secondary current=1')
p('J22-P2 5.4', 'Power Lines', 'Power delivered=72 MW; Efficiency 1=98; Efficiency 2=94; Efficiency 3=98; Voltage=25', {'Current in the line': '3200 A'}, unit='Power delivered=0.072 GW; Efficiency 1=98; Efficiency 2=94; Efficiency 3=98; Voltage=25000 V', zero='Voltage', miss='Voltage=25', bad='Power delivered=1; Efficiency 1=120; Voltage=1')
c('Power Lines', 'Power sent=500 kW; Voltage=10.0; Resistance=4.00', {'Power lost in line': '1.00e4 W', 'Percentage lost': '2.00 %'})

# --- Nuclear
c('Half-Life and Decay', 'Amount at start=800; Half-life=5.00 h; Time=15.0 h', {'Amount left': '100', 'Percentage left': '12.5 %', 'Decay constant': a(log(2)/18000, 3, 's-1')}, unit='Amount at start=800; Half-life=300 min; Time=900 min', zero='Half-life', miss='Amount left=5', bad='Amount at start=5; Amount left=10; Half-life=2')
p('J20-P2 6.2', 'Half-Life and Decay', 'Amount left=0.993; Decay=1.54e-10 year-1; Time=2.00e9 years', {'Amount at start': '1.35'})
p('J22-P2 27', 'Half-Life and Decay', 'Amount at start=100; Half-life=4 days; Time=12 days', {'Amount left': '13'})
p('J22-P2 28', 'Half-Life and Decay', 'Half-life=10 ms', {'Decay constant': '69 s-1'})
c('Activity', 'Mass=2.00 g; Its molar=60.0; Half-life=5.27 years', {'Number of nuclei': a(6.02e23/30, 3), 'Activity': a(6.02e23/30*log(2)/(5.27*31557600), 3, 'Bq')}, unit='Mass=0.00200 kg; Its molar=0.0600 kg mol-1; Half-life=1924.8675 days', zero='Mass', miss='Mass=2', bad='Mass=2; Its molar=-60; Half-life=5')
c('Inverse Square Law', 'Intensity (or count) 1=820; Distance 1=0.200; Distance 2=0.400; Background=20', {'Intensity (or count) 2': '220'}, unit='Intensity (or count) 1=820; Distance 1=20.0 cm; Distance 2=40.0 cm; Background=20', zero='Distance 2', miss='Distance 2=3', bad='Intensity (or count) 1=10; Distance 1=1; Distance 2=2; Background=20')
p('J19-3BB 2.1', 'Inverse Square Law', 'Intensity (or count) 1=3.4e-8; Distance 1=11; Distance 2=7.0', {'Intensity (or count) 2': '8.4e-8'})
c('Inverse Square Law', 'Find from=power; Power=60.0; Distance=2.00', {'Intensity': a(60/16/pi, 3, 'W m-2')})
p('J20-P2 5.5', 'Nuclear Radius', 'Nucleons A=197; Its radius=6.98; Nucleons, another=107', {'Radius of that one': '5.70 fm'}, unit='Nucleons A=197; Its radius=6.98e-15 m; Nucleons, another=107', zero='Its radius', miss='Nucleons A=197', bad='Nucleons A=1.5; Its radius=3')
c('Nuclear Radius', 'Nucleons A=56; R0=1.25', {'Its radius': a(1.25*56**(1/3), 3, 'fm'), 'Density of nucleus': a(3*1.67e-27/(4*pi*1.25e-15**3), 3, 'kg m-3')})
p('J20-P2 30', 'Binding Energy', 'The mass=the nucleus; Protons=3; Nucleons=7; Mass=7.01436', {'Mass defect': '0.04216 u', 'Binding energy': a(.04216*931.5, 5, 'MeV')}, zero='Mass', miss='Protons=3; Nucleons=7; Mass=7.01436', bad='The mass=the nucleus; Protons=8; Nucleons=7; Mass=7')
p('J22-P2 6.2', 'Binding Energy', 'The mass=the nucleus; Protons=26; Nucleons=56; Mass=9.288e-26 kg', {'Binding energy': '494.9 MeV'})
c('Binding Energy', 'Protons=2; Nucleons=4; The mass=the whole; Mass=4.00260', {'Mass defect': a(2*1.00783+2*1.00867-4.0026, 4, 'u')})
p('J19-P2 6.4', 'Energy of a Reaction', '', {'Energy released': '168 MeV'}, table=[['R', '1', '235.044'], ['R', '1', '1.0087'], ['P', '1', '141.930'], ['P', '1', '89.908'], ['P', '4', '1.0087']], miss=[['R', '1', '235']], bad=[['R', '1.5', '235'], ['P', '1', '234']], zero=[['R', '1', '0'], ['P', '1', '234']])
c('Energy of a Reaction', 'The table=masses in kg', {'Energy released': '11.3 MeV'}, table=[['R', '1', '5.000e-27'], ['P', '1', '4.980e-27']])
c('Energy of a Reaction', 'The table=binding', {'Energy released': '17.6 MeV'}, table=[['R', '1', '2.2'], ['R', '1', '8.5'], ['P', '1', '28.3'], ['P', '1', '0']])
c('Energy of a Reaction', 'The table=masses in u; Energy=17.6', {'Mass': a(2.01355+3.01550-4.00151-17.6/931.5, 6, 'u')}, table=[['R', '1', '2.01355'], ['R', '1', '3.01550'], ['P', '1', '4.00151'], ['P', '1', '']])
p('J20-P2 31', 'E=mc2', 'Mass that=6.0e-6; in time=1 h; Power= MW', {'Power': '150 MW'}, unit='Mass that=6.0e-3 g; in time=3600; Power= MW', zero='Mass that', miss='in time=1', bad='Mass that=-1')

# --- Astrophysics
p('J22-3BA 1.3', 'Telescope', 'Magnification=750; Between=17.4', {'Eyepiece focal length': '0.0232 m'}, unit='Magnification=750; Between=1740 cm', zero='Magnification', miss='Magnification=5', bad='Magnification=-5; Between=1')
c('Telescope', 'Objective=1.20; Eyepiece=40.0 mm; Angle without=0.500', {'Magnification': '30.0', 'Angle through it': '15.0 \xb0'})
p('J20-3BA 1.2', 'Telescope Resolution', "Wavelength=450; Telescope's=0.21; Distance=1.25e7", {'Smallest angle': '2.1e-6 rad', 'Smallest size seen': '27 m'}, unit="Wavelength=4.50e-7 m; Telescope's=21 cm; Distance=12500 km", zero="Telescope's", miss='Wavelength=450', bad="Wavelength=450; Telescope's=-1")
p('J20-3BA 1.3', 'Telescope Resolution', "Telescope's=2.4; Another's=0.21", {'Collects, to that one': '130'})
p('J19-3BA 2.5', 'Magnitude, Distance', 'Apparent=0.34; Absolute=2.65', {'Distance': '3.45 pc'}, miss='Apparent=1', zero='Apparent=1; Distance=0', bad='Apparent=1; Distance=-5')
p('J20-3BA 2.4', 'Magnitude, Distance', 'Apparent=2.2; Distance=228 ly', {'Absolute magnitude M': '-2.03'})
p('J22-3BA 3.2', 'Magnitude, Distance', 'Apparent=12.8; Distance=760 Mpc', {'Absolute magnitude M': '-26.6'})
p('J22-3BA 3.3', 'Brightness of Stars', "Dimmer=-22.8; Brighter=-26.6", {'Times brighter': '33.0'}, miss='Dimmer=1', zero='Times=0', bad='Dimmer=1; Times=-2')
c('Star: Wien and Stefan', 'Surface=5800; Radius=6.96e8', {'Peak wavelength': '500 nm', 'Power output': a(5.67e-8*4*pi*6.96e8**2*5800**4, 3, 'W')}, unit='Surface=5527 \xb0C; Radius=696000 km', zero='Surface', miss='Distance=5', bad='Surface=-5')
p('J20-3BA 4.1', 'Two Stars Compared', 'Radius of star 1=1.4e10; Temperature of star 1=53000; Radius of star 2=7.0e8; Temperature of star 2=5700', {'Power 1 / power 2': '3.0e6'}, unit='Radius of star 1=1.4e7 km; Temperature of star 1=53000; Radius of star 2=7.0e5 km; Temperature of star 2=5700', zero='Radius of star 2', miss='Radius of star 1=5', bad='Radius of star 1=-5; Radius of star 2=1')
c('Doppler, Red Shift', 'Wavelength in=656.3; Wavelength seen=662.9', {'Red shift z': a(6.6/656.3, 3), 'Speed away': a(6.6/656.3*C, 3, 'm s-1')}, unit='Wavelength in=6.563e-7 m; Wavelength seen=6.629e-7 m', zero='Wavelength in', miss='Wavelength in=656', bad='Wavelength in=400; Wavelength seen=900', work=['moves away'])
c('Doppler, Red Shift', 'Measured=frequency; Frequency sent=1420 MHz; Frequency seen=1421 MHz', {'Speed away': a(-C/1420, 3, 'm s-1')}, work=['towards'])
c("Hubble's Law", 'Red shift=0.0500', {'Speed away': '1.50e4 km s-1', 'Distance': a(1.5e4/65, 3, 'Mpc'), 'Age of the Universe': a(3.08e19/65/31557600, 3, 'years')}, zero='Red shift', miss='Hubble=', bad='Red shift=-1')
p('J22-3BA 2.3', "Binary Star's Orbit", 'Wavelength in=486.136; Longest=486.498; Shortest=485.672; Period=2.5', {'Speed in the orbit': '255 km s-1', 'Radius of the orbit': '8.8e9 m'}, unit='Wavelength in=4.86136e-7 m; Longest=4.86498e-7 m; Shortest=4.85672e-7 m; Period=60 h', zero='Wavelength in', miss='Longest=486', bad='Wavelength in=486; Longest=485; Shortest=486')
p('J20-3BA 2.5', 'Black Hole', 'Mass=15', {'Event horizon radius': '4.4e4 m'}, unit='Mass=2.985e31 kg', zero='Mass', miss='', bad='Mass=-1')
p('J22-3BA 3.4', 'Black Hole', 'Mass=7.1e11', {'Average density in it': '3.7e-5 kg m-3'})

# --- Medical
p('J22-3BB 1.2', 'Lens Equation', 'Power=4.0; Lens to object=0.75', {'Lens to image': '0.38 m', 'Magnification': '0.50'}, unit='Power=4.0; Lens to object=75 cm', zero='Lens to object', miss='Magnification=4', bad='Power=4; Lens to object=0.25')
c('Lens Equation', 'Focal=0.100; Lens to object=0.0600', {'Lens to image': '-0.150 m', 'Magnification': '-2.50'}, work=['virtual'])
c('Glasses for an Eye', 'Its far point=0.550', {'Power of the lens': a(-1/.55, 3, 'D')}, unit='Its far point=55.0 cm', zero='Its far point', miss='', bad='Its far point=-1')
p('J19-3BB 1.3', 'Glasses for an Eye', 'Its far point=0.55; Object=20.5', {'Power of the lens': '-1.8 D'})
c('Glasses for an Eye', 'The eye has=hypermetropia; Its near point=1.20', {'Power of the lens': a(4-1/1.2, 4, 'D')}, bad='The eye has=hypermetropia; Its near point=0.2')
p('J22-3BB 3.3', 'Sound Level in dB', 'Intensity level=30', {'Intensity': '1.0e-9 W m-2'}, zero='Intensity=0', miss='', bad='Intensity=-1')
p('J19-3BB 2.2', 'Sound Level in dB', 'Intensity level=65; Its level=42', {'Intensity / other one': '200', 'Difference of levels': '23 dB'})
p('J20-3BB 4.3', 'Ultrasound Reflection', 'Impedance Z1=1.70e6; Impedance Z2=429', {'Percentage reflected': '99.9 %', 'Percentage transmitted': '0.101 %'}, zero='Impedance Z1', miss='Impedance Z1=5', bad='Impedance Z1=5; Percentage reflected=100')
c('Ultrasound Reflection', 'Density 1=1000; Speed of sound in 1=1500; Density 2=1900; Speed of sound in 2=4000', {'Percentage reflected': a(100*((7.6-1.5)/(7.6+1.5))**2, 3, '%')}, unit='Density 1=1.000 g cm-3; Speed of sound in 1=1.500 km s-1; Density 2=1.900 g cm-3; Speed of sound in 2=4.000 km s-1')
c('Ultrasound Scan', 'Speed=1540; Time=65.0; Frequency=3.50', {'Depth or thickness': '0.0501 m', 'Wavelength': a(1540/3.5e6*1e3, 3, 'mm')}, unit='Speed=1.540 km s-1; Time=0.0650 ms; Frequency=3500 kHz', zero='Time', miss='Speed=1540', bad='Speed=1540; Time=-1')
p('J20-3BB 3.1', 'X-ray Absorption', 'Attenuation=0.15 cm-1; Thickness=11 cm', {'Percentage through': '19 %', 'Half-value thickness': '0.046 m'}, unit='Attenuation=15 m-1; Thickness=110 mm', zero='Attenuation', miss='Thickness=2', bad='Intensity going=1; Intensity coming=2; Thickness=1')
p('J22-3BB 2.2 (1st step)', 'X-ray Absorption', 'Intensity going=0.013; Attenuation=58.3; Thickness=0.04', {'Intensity coming out': '0.0013'})
c('X-ray Absorption', 'Half-value=2.00 mm; Density=11.3 g cm-3', {'Attenuation coeff. \xb5': a(log(2)/.002, 3, 'm-1'), 'Mass attenuation coeff.': a(log(2)/.002/11300, 3, 'm2 kg-1')})
c('X-ray Tube', 'Tube voltage=80.0; Tube current=5.00', {'Greatest photon energy': '1.28e-14 J', 'Shortest wavelength': a(h*C/1.28e-14, 3, 'm'), 'Power put in': '400 W'}, unit='Tube voltage=80000 V; Tube current=0.00500 A', zero='Tube voltage', miss='Tube current=5', bad='Tube voltage=-5')
c('Effective Half-Life', 'Physical=8.00; Biological=80.0', {'Effective half-life': a(1/(1/8+1/80), 3, 'days')}, unit='Physical=192 h; Biological=1920 h; Effective= days', zero='Physical', miss='Physical=8', bad='Physical=8; Effective=9')

# --- Engineering
p('J19-3BC 1.3', 'Angular Acceleration', 'Angular speed at start=2.9 rev s-1; Angular speed at end=0; Time=89 ms', {'Average acceleration': '-200 rad s-2', 'Angle turned': '0.81 rad'}, unit='Angular speed at start=174 rev min-1; Angular speed at end=0; Time=0.089', zero='Time', miss='Time=5', bad='Time=-1; Angular speed at start=2; Angular speed at end=1')
c('Angular Acceleration', 'Angle=50.0; Angular speed at start=0; Moment=0.200; Resultant=5.00', {'Angular acceleration': '25.0 rad s-2', 'Angular speed at end': '50.0 rad s-1', 'Time': '2.00 s'})
p('J19-3BC 1.1', 'Rotational Energy', 'Kinetic=10.3; Angular speed=2.9 rev s-1', {'Moment of inertia': '0.062 kg m2'}, unit='Kinetic=0.0103 kJ; Angular speed=174 rev min-1', zero='Angular speed', miss='Kinetic=5', bad='Kinetic=-5; Angular speed=1')
c('Rotational Energy', 'Force=30.0; Its radius=0.200; Angular speed=50.0; Angle=10.0 rev', {'Torque': '6.00 N m', 'Power': '300 W', 'Work done': a(120*pi, 3, 'J')})
c('Angular Impulse', 'Moment=1.50; Angular speed at start=20.0; Angular speed at end=-10.0; Time=3.00', {'Angular impulse': '-45.0 kg m2 s-1', 'Torque': '-15.0 N m'}, zero='Time', miss='Moment=2', bad='Moment=-2; Angular speed at start=1; Angular speed at end=2', unit='Moment=1.50; Angular speed at start=190.98593 rev min-1; Angular speed at end=-95.492966 rev min-1; Time=3000 ms')
c('Moment of Inertia', '', {'Moment of inertia': '1.56 kg m2'}, table=[['2', '3.10', '0.500'], ['', '0.500', '0.100']], miss=[['2', '3', '']], bad=[['1', '-3', '1']], zero=[['1', '0', '1']])
p('J20-3BC 2.2', 'Joined Flywheels', 'Moment of inertia 1=7.2; Angular speed 1=95; Moment of inertia 2=11.5; Angular speed 2=-45', {'Speed when joined': '8.9 rad s-1'}, zero='Moment of inertia 1', miss='Angular speed 1=5', bad='Moment of inertia 1=-7; Angular speed 1=95; Moment of inertia 2=11; Angular speed 2=-45')
p('J20-3BC 2.3', 'Joined Flywheels', 'Moment of inertia 1=7.2; Angular speed 1=95; Speed when=8.9; Torque=600', {'Angular impulse on 1': '620 kg m2 s-1', 'Time slipping': '1.0 s'})
c('First Law, W=pDV', 'Constant=100 kPa; Volume at start=2.00e-3; Volume at end=5.00e-3; Energy in=750', {'Work done by the gas': '300 J', 'Rise of internal energy': '450 J'}, unit='Constant=100000 Pa; Volume at start=2.00 dm3; Volume at end=5.00 dm3; Energy in=0.750 kJ', miss='Constant=100', zero='Constant', bad='Constant=-100; Volume at start=1; Volume at end=2')
c('First Law, W=pDV', 'Work=-200; Energy in=0', {'Rise of internal energy': '200 J'})
p('J22-3BC 3.2', 'Adiabatic, Isothermal', 'Pressure before=1.0e5 Pa; Pressure after=67e5 Pa', {'Compression V1/V2': '20'}, unit='Pressure before=100 kPa; Pressure after=6.7 MPa', zero='Pressure before', miss='Pressure before=1', bad='Pressure before=-1; Pressure after=5')
c('Adiabatic, Isothermal', 'Pressure before=100 kPa; Pressure after= kPa; Volume before=5.00e-4; Temperature before=300; Volume after=1.00e-4', {'Pressure after': a(100*5**1.4, 3, 'kPa'), 'Temperature after': a(300*5**.4, 3, 'K')})
p('J20-3BC 4.2', 'Adiabatic, Isothermal', 'The change=isothermal; Pressure before=1.01e5 Pa; Volume before=3.80e-4; Pressure after=1.83e5 Pa', {'Volume after': '2.10e-4 m3'})      # then 2.80e-4 - 1.23e-4 ... V = 3.80e-4-1.00e-4-...
c('Engine Power', 'Calorific=44.0; Fuel=1.50 g s-1; Area=250; Cycles=20.0; Cylinders=4; Output=60.0; Its angular=2400', {'Input power': '6.60e4 W', 'Indicated power': '2.00e4 W', 'Brake (output) power': a(60*80*pi, 3, 'W'), 'Mechanical efficiency': a(60*80*pi/200, 3, '%'), 'Overall efficiency': a(60*80*pi/660, 3, '%')}, zero='Fuel=0; Calorific=44', miss='Calorific=44', bad='Indicated=100; Brake=200', unit='Calorific=44000 kJ kg-1; Fuel=0.00150 kg s-1; Area=0.250 kJ; Cycles=20.0; Cylinders=4; Output=0.0600 kN m; Its angular=40.0 rev s-1')
p('J20-3BC 5.2', 'Heat Engine, COP', 'Hot=175 \xb0C; Cold=30 \xb0C; Work=2.9 MJ or MW; QC=6.4 MJ or MW', {'Greatest efficiency': '32.4 %', 'Efficiency': '31 %'}, zero='Hot temperature=0; Cold=0', miss='Hot=400', bad='Hot=300; Cold=400')
p('J19-3BC 4.2', 'Heat Engine, COP', 'It is=a heat pump; Hot=160 \xb0C; Cold=20 \xb0C', {'Greatest COP': '3.09'})
p('J22-3BC 4.1', 'Heat Engine, COP', 'It is=a refrigerator; QH=65; Work=28; Hot=308; Cold=278', {'QC, cold side': '37 J or W', 'COP': '1.3', 'Greatest COP': '9.27'}, work=['allowed'])

# --- Turning points
c("Electron's e/m", 'Gun=300; Flux=1.20; Radius=0.0487', {"Specific charge e/m": a(600/(1.2e-3*.0487)**2, 3, 'C kg-1')}, unit='Gun=0.300 kV; Flux=0.00120 T; Radius=4.87 cm', zero='Gun', miss='Gun=3', bad='Gun=300; Flux=1; Radius=-1')
c("Electron's e/m", 'Method=gun V, crossed; Gun=1000; Flux=1.50; Voltage=1400; Plates=0.0500', {'Speed': a(28000/1.5e-3, 3, 'm s-1'), 'Specific charge e/m': a((28000/1.5e-3)**2/2000, 3, 'C kg-1')})
c("Electron's e/m", 'Method=speed; Speed=1.00e7; Flux=1.00; Radius=0.0570', {'Specific charge e/m': a(1e7/(1e-3*.057), 3, 'C kg-1')})
p('J19-3BD 1.2', "Millikan's Oil Drop", 'Speed falling=1.0e-4; Viscosity=1.8e-5; Density=880', {'Radius of the drop': '9.7e-7 m'}, unit='Speed falling=0.10 mm s-1; Viscosity=1.8e-5; Density=0.880 g cm-3', zero='Density', miss='Density=880', bad='Density=-880; Speed falling=1; Viscosity=1')
p('J22-3BD 2.2', "Millikan's Oil Drop", 'Speed falling=3.8e-5; Viscosity=1.8e-5; Density=910', {'Mass of the drop': '7.7e-16 kg'})
p('J22-3BD 2.4', "Millikan's Oil Drop", 'Speed falling=3.8e-5; Viscosity=1.8e-5; Density=910; Voltage=715; Plates=11.6; Speed rising=1.1e-4', {'Charge on it': '4.8e-19 C'})
c("Millikan's Oil Drop", 'Mass=9.80e-16; Voltage=200; Plates=10.0', {'Charge on it': a(9.8e-16*g*.01/200, 3, 'C'), 'Charge in e': a(9.8e-16*g*.01/200/e, 3)})
p('J20-3BD 4.1', 'Relativity', 'Speed=0.95; Proper length=2500', {'Length (contracted)': '780 m'}, unit='Speed=2.85e8 m s-1; Proper length=2.500 km', miss='Proper length=0.95', bad='Speed=1.1; Proper length=2', zero='Factor=0; Proper length=1')
c('Relativity', 'Speed=0.994; Proper time=2.20 \xb5s; Particle=none', {'Time seen (dilated)': a(2.2e-6/sqrt(1-.994**2), 3, 's')})
p('J19-3BD 4.3', 'Relativity', 'Speed=0.95; Particle=electron; Kinetic= J', {'Kinetic energy': a((1/sqrt(1-.95**2)-1)*Me*9e16, 2, 'J')})
p('J22-3BD 4.2', 'Relativity', 'Factor=2.0', {'Speed': '0.87 c'})
c('Relativity', 'Particle=proton; Kinetic=1000', {'Total energy': a(1000+Mp*9e16/1.6e-13, 3, 'MeV')})
c('Relativity', 'Particle=another; Rest energy=105.7; Total=211.4', {'Factor gamma': '2.000'})
p('J22-3BD 3.2', "Speed of Light", 'Wheel=8500; Teeth=720; Turns=620 rev min-1', {'Speed of light': '2.53e8 m s-1'}, unit='Wheel=8.500 km; Teeth=720; Turns=10.33333', zero='Wheel', miss='Teeth=720', bad='Teeth=720.5; Wheel=8; Turns=5')

# --- Electronics
c('Op-Amp', 'Feedback=100; Input Rin=10.0; Input voltage=0.200', {'Gain': '-10.0', 'Output voltage': '-2.00 V'}, unit='Feedback=100000 ohm; Input Rin=10000 ohm; Input voltage=200 mV', zero='Input Rin', miss='Feedback=100', bad='Feedback=-1; Input Rin=1; Input voltage=1')
p('J22-3BE 1.3', 'Op-Amp', 'Feedback=20; Input Rin=1; Input voltage=0.50; Supply=6.0; The supply is=+V and -V', {'It saturates at': '-6.0 V'}, work=['saturates'])
c('Op-Amp', 'Amplifier=non-inverting; Feedback=90.0; Input Rin=10.0; Input voltage=0.300', {'Gain': '10.0', 'Output voltage': '3.00 V'})
p('J22-3BE 1.4', 'Op-Amp', 'Amplifier=summing; Feedback=27; Input Rin=18; Input V1=1.0; Resistor R2=36; Input V2=1.0', {'Output voltage': '-2.3 V'})
c('Op-Amp', 'Amplifier=difference; Feedback=50.0; Input Rin=10.0; V+=0.600; V-=0.200', {'Output voltage': '2.00 V'})
c('Op-Amp', 'Amplifier=open; V+=2.10; V-=2.00; Supply=9.0; The supply is=+V and -V', {'Output voltage': '9.0 V'})
c('LC Filter, Q Factor', 'Inductance=2.00; Capacitance=100; Bandwidth=10.0', {'Resonant frequency': a(1/(2*pi*sqrt(2e-13))/1e3, 3, 'kHz'), 'Q factor': a(1/(2*pi*sqrt(2e-13))/1e4, 3)}, unit='Inductance=0.00200 H; Capacitance=0.100 nF; Bandwidth=10000 Hz', zero='Inductance', miss='Inductance=2', bad='Inductance=-2; Capacitance=1')
p('J20-3BE 2.1', 'LC Filter, Q Factor', 'Inductance=3.3; Resonant=1053', {'Capacitance C': '6.9 pF'})
p('J20-3BE 3.2', 'Digital Sampling', 'Bits=16', {'Levels': '65536'}, miss='', zero='Bits', bad='Bits=2.5')
p('J20-3BE 3.3', 'Digital Sampling', 'Sampling=44.1; Bits=16; Channels=2; Time=3.5 min', {'Size of the data': '37 MB'})
c('Digital Sampling', 'Highest=20.0; Levels=200', {'Bits per sample': '8', 'Sampling rate': '40.0 kHz'})
p('J22-3BE 3.5', 'AM and FM Bandwidth', 'Modulation=FM; Highest=15; Frequency=75', {'Bandwidth': '180 kHz'}, unit='Modulation=FM; Highest=15000 Hz; Frequency=75000 Hz', zero='Highest=0', miss='Modulation=FM; Highest=15', bad='Highest=-1')
c('AM and FM Bandwidth', 'Highest=4.50; Whole=1.00 MHz', {'Bandwidth': '9.00 kHz', 'Stations that fit': '111'}, work=['111 whole stations'])

# --- What is empty can be asked for, and is not taken as its usual value
c('Pendulum and Spring', 'Length=0.800; Oscillations=20; in time=35.9', {'g': a(4*pi**2*.8/(35.9/20)**2, 3, 'N kg-1')})
c('Diffraction Grating', 'Lines=500; Wavelength=650; Angle=40.5', {'Order n': '2.00'}, bad='Lines=500; Wavelength=650; Angle=30')
c('Force on a Wire', 'Flux=0.200; Current=5.00; Length=0.300; Force=0.150', {'Angle wire to field': '30.0 \xb0'})
c('Induced EMF', 'Area=1.50e-3; Flux density at start=0.400; Flux density at end=0; Time=0.0200; Induced emf=6.00', {'Number of turns': '200'})
c('Diffraction Grating', 'Lines=300; Wavelength=589; Grating to=1.50', {'Middle to the spot': a(1.5*tan(asin(.589*.3)), 3, 'm'), 'Between the two at n': a(2*D(asin(.589*.3)), 3, '\xb0')})
c("Newton's Second Law", 'It moves=down a slope; Mass=5.00; Slope=30.0; Friction=6.00; Pull=0', {'Acceleration': a(g/2-6/5, 3, 'm s-2')})
c('Op-Amp', 'Amplifier=summing; Feedback=10.0; Input Rin=10.0; Input V1=1.00; Resistor R2=20.0; Input V2=2.00; Resistor R3=5.00; Input V3=0.500', {'Output voltage': '-3.00 V'}, bad='Amplifier=summing; Feedback=10; Input Rin=10; Input V1=1; Resistor R2=20; Input V2=2; Input V3=0.5', miss='Amplifier=summing; Feedback=10; Input Rin=10; Input V1=1; Resistor R2=20; Input V2=2; Resistor R3=5')
c('SHM', 'Maximum speed=2.00; Maximum acceleration=50.0', {'Angular frequency': '25.0 rad s-1', 'Amplitude': '0.0800 m'})
c('SHM', 'Amplitude=0.100; Displacement=-0.0600; Angular=5.00', {'Speed there': '0.400 m s-1', 'Acceleration there': '1.50 m s-2'})
c('Wave Speed and Phase', 'Wavelength=0.500; Points=0.750', {'Phase difference': '540 \xb0', 'less whole turns': '180 \xb0'})
c("Hubble's Law", 'Distance=100', {'Speed away': '6500 km s-1'}, bad='Red shift=2')
c('Relativity', 'Particle=electron; Kinetic=1000', {'Total energy': a(1000+Me*9e16/1.6e-13, 3, 'MeV')}, work=['always less than c'])
c('Heating, Melting', 'Mass=0.500; Specific=4200; Temperature at start=20.0; Energy=42.0 kJ', {'Temperature at end': '40.0 \xb0C'}, work=['It is heated'])
c('Induced EMF', 'Number=100; Area=2.00e-3; Flux density at end=0; Time=0.0500; Induced emf=2.00', {'Flux density at start': '0.500 T'}, bad='Number=100; Area=2e-3; Flux density at end=0.1; Time=0.05; Induced emf=2')
p('J22-3BA 2.3', "Binary Star's Orbit", 'Longest=486.498; Shortest=485.672', {'Speed in the orbit': '255 km s-1'})
c('% Uncertainty', 'Value=24.0; Uncertainty=0.5', {'Percentage uncertainty': '2.1 %'}, bad='Value=24; Percentage difference=4')
c('SHM', 'Amplitude=0.100; Angular=5.00; Speed there=0.400', {'Displacement': '0.0600 m'}, work=['({v}/{omega})^{2}', 'x can be + or -'])

# --- What the check of June 2021, 2023 and 2024 found (docs/reports/REPORT-sci-phys.md): each of these was missing, or wrong without a word
# Measurements
c('Mean of Readings', 'Use=Root', {'Root mean square': a(sqrt((400**2+500**2+600**2)/3), 3)}, table=[['400'], ['500'], ['600']], miss=[['400']])
c('Mean of Readings', 'Mean, to=5.00', {'The other reading': '6.00'}, table=[['4.00'], ['5.00']])
c('Gradient of a Graph', 'x of point 1=1.0; y of point 1=2.0; x of point 2=5.0; y of point 2=14.0', {'Meets the x axis at': a(1/3, 2)})
c('Area Under a Graph', '', {'Area under the line': a(.5*2*3+4*3+.5*4*3, 3), 'Mean y': a(21/10, 2)}, table=[['0', '0'], ['2.00', '3.00'], ['6.00', '3.00'], ['10.0', '0']], miss=[['1', '2']], bad=[['0', '1'], ['2', '2'], ['1', '3']], zero=[['0', '0']])
c('Area Under a Graph', 'Area, to=12.0', {'y': '4.00'}, table=[['0', '0'], ['3.00', ''], ['6.00', '0']], bad=[['0', ''], ['3', ''], ['6', '1']])
c('Area Under a Graph', 'Area, to=', {'Area inside the loop': '6.0'}, table=[['1.0', '1.0'], ['3.0', '1.0'], ['3.0', '4.0'], ['1.0', '4.0'], ['1.0', '1.0']])
c('Area Under a Graph', 'Area from=counted; Squares=24; Width=0.10; Height=5.0', {'Area': '12'}, miss='Area from=counted; Squares=24')
c('Moment of Inertia', 'The rest=3.54', {'Moment of inertia': '80 kg m2'}, table=[['5', '9.0', '1.3']])
c('Moment of Inertia', 'The rest=2.27', {'Moment of inertia': '3.97 kg m2'}, table=[['4', '8.82', '0.0945'], ['5', '1.06', '0.512']])
c('Moment of Inertia', 'The rest=2.59', {'Moment of inertia': '34.0 kg m2'}, table=[['5', '0.549', '0.431'], ['4', '0.196', '0.554'], ['3', '8.16', '1.12']])
c('Moment of Inertia', 'The rest=1.99', {'Moment of inertia': '222 kg m2'}, table=[['5', '5.16', '1.99'], ['6', '4.05', '1.31'], ['5', '5.42', '1.53'], ['1', '3.54', '1.88']])
c('Moment of Inertia', 'The rest=3.02', {'Moment of inertia': '22.0 kg m2'}, table=[['2', '7.72', '1.11']])
c("Millikan's Oil Drop", 'Mass of the drop=3.4e-15; Voltage=250; Plates=5.0 mm', {'Charge in e': '4.2'}, work=['whole number of e: 4'])
c('Change, %, Ratio', 'Second=36; Percentage=20', {'First, or true value': '30', 'Change, difference': '6'})
c('Change, %, Ratio', 'Second=45.0; Percentage=-25.0', {'First, or true value': '60.0'})
c('Change, %, Ratio', 'Change=6.00; Second /=1.50', {'First, or true value': '12.0'})
c('Gravity: Force, g, V', 'Its mass=6.42e23; Its radius=3.40e6; Field=3.72; Mass there=10.0', {'Escape velocity': '5020 m s-1'}, work=['it agrees'], bad='Its mass=6.42e23; Its radius=3.40e6; Field=5.00')
c('Gravity: Force, g, V', 'Its mass=6.42e23; Its radius=3.40e6; Field=2.00', {'Height above surface': '1.23x106 m'}, work=['this is higher up'])
c('Transformer', 'Primary turns=100; Primary voltage=230; Secondary voltage=6.0', {'Secondary turns': '3'}, work=["would be 2.61"])
c('% Uncertainty', 'Value measured=9.5; Uncertainty=0.5; Accepted=10', {'Percentage difference': '5.0 %'}, work=['within the uncertainty'])
c('Change, %, Ratio', 'First=40.0; Second=46.0', {'Change, difference': '6.0', 'Percentage change': '15 %', 'Second / first (times)': '1.15'}, zero='First', miss='First=40', bad='First=0; Second=5')
c('Change, %, Ratio', 'First=80.0; Percentage=-25', {'Second value': '60'})
p('24-P2 5.1', 'Proportional, Powers', 'y goes=1.5; x at first=1.00; x then=2.00', {'y then / y first': '2.83'}, zero='x at first', miss='y goes=1.5', bad='y goes=1.5; x at first=-1; x then=2')
c('Proportional, Powers', 'x then / x=2.00; y then / y=0.250', {'y goes as x to power': '-2.00'})
c('Test a Relationship', 'Is it=y=k/x', {'The readings': 'fit', 'Least k': '24.0'}, table=[['2.00', '12.0'], ['3.00', '8.00'], ['4.00', '6.00']], miss=[['1', '2']], bad=[['0', '1'], ['2', '3']], zero=[['0', '0'], ['1', '1']])
c('Test a Relationship', '', {'The readings': "don't fit"}, table=[['1.00', '2.00'], ['2.00', '8.00']])
c('Test a Relationship', 'Is it=y=k/x2', {'The readings': 'fit'}, table=[['1.00', '36.0'], ['2.00', '9.00'], ['3.00', '4.00']])
c('Test a Relationship', 'Is it=y=kx2', {'The readings': 'fit', 'Greatest k': '3.00'}, table=[['1.00', '3.00'], ['2.00', '12.0']])
c('Test a Relationship', 'Is it=exp', {'The readings': 'fit'}, table=[['0', '80.0'], ['1.00', '40.0'], ['2.00', '20.0']], bad=[['0', '8'], ['0', '4'], ['1', '2']], miss=[['0', '80'], ['1', '40']])
c('Exponential, Log-Log', 'Intercept=2.00; k: the=-0.500; x=3.00', {'A': a(exp(2), 3), 'y': a(exp(.5), 3)}, zero='k: the=0', miss='x=2', bad='A=-2; k: the=1; x=1')
c('Exponential, Log-Log', 'The law=y=Ax; Intercept=2.00; k: the=-0.500; x=16.0', {'A': '100', 'y': '25.0'})
# Particles and quantum
p('21-P1 1.1', 'Specific Charge', 'Protons=22; Nucleons=48', {'Neutrons N': '26'})
c('Specific Charge', 'Protons=22; Neutrons=26', {'Specific charge': '4.39e7 C kg-1'}, work=['A=Z+N=48'], bad='Protons=22; Neutrons=26; Nucleons=47')
c('Specific Charge', 'It is=another; Charge=3.2e-19; Mass=6.4e-27', {'Specific charge': '5.0e7 C kg-1', 'Field that holds it up': a(g*6.4e-27/3.2e-19, 2, 'V m-1')}, work=['points up'])
p('24-P2 27', 'Specific Charge', 'It is=another; Specific charge=-7.1e7', {'Field that holds it up': '1.4e-7 V m-1'}, work=['points down'])
c('Photons', 'Wavelength=620 nm; Voltage=2.00; Planck=', {'Planck constant h': a(2*e*620e-9/C, 3, 'J s')})
c('Photons', 'Voltage=2.00', {'Photon energy': '3.20e-19 J', 'Wavelength': a(h*C/3.2e-19*1e9, 3, 'nm')})
c('Photoelectric Effect', 'Wavelength=580 \xb5m; Work=2.30', {'Photoelectrons': 'none'}, work=['Check the unit'])
c('de Broglie Wavelength', 'Speed=1.0e6', {}, work=['Electron: m='])
c('Kinetic Energy', 'Mass=8.02e-26; Kinetic=215 MeV', {'Speed': '2.93e7 m s-1'})
c('Kinetic Energy', 'Mass=4.00 u; Speed=1.50e7', {'Kinetic energy': a(.5*4*1.661e-27*2.25e14, 3, 'J')}, bad='Mass=9.11e-31; Speed=4e8')
# Waves
c('Wave Speed and Phase', 'Wave speed=1500; Frequency=50.0 kHz; Distance=3.00', {'Waves in that distance': '100'})
c('Wave Speed and Phase', 'Wave speed=8.00; Wavelength=20.0; You move=-4.00', {'Frequency you meet': '0.600 Hz'}, bad='Wave speed=4e8; Wavelength=2')
c('Wave Speed and Phase', 'Phase difference=0.5 pi rad; Wavelength=0.40', {'Points this far apart': '0.1 m'})
c('Stationary Waves', 'Length=0.80; Frequency=100', {'Wave speed': '160 m s-1', 'Node to next node': '0.80 m'}, work=['the first'], bad='Length=8e6; Frequency=100')
p('21-P1 19', 'Diffraction Grating', 'Order=2; Wavelength=650; Same angle=3', {'and its wavelength': '433.3 nm'}, zero='Wavelength')
c('Diffraction Grating', 'Lines=500; Wavelength=650', {}, work=['Order taken: 1'])
c('Refraction, Critical', 'Find=Way; n of where=1.47; n of the other=1.41', {'Critical angle': a(D(asin(1.41/1.47)), 3, '\xb0'), 'Angle going in, air': a(D(asin(sqrt(1.47**2-1.41**2))), 3, '\xb0')}, bad='Find=Way; n of where=1.4; n of the other=1.5', miss='Find=Way')
p('23-P1 4.4', 'Refraction, Critical', 'Find=Way; Critical angle=41.8; Between=45; n of where=1.50', {'Angle going in, air': a(D(asin(1.5*sin(R(45-41.8)))), 2, '\xb0')}, work=['Faces at'])
c('Refraction, Critical', 'Find=Critical; n of where=1.52', {}, work=['air (n=1)'])
# Mechanics
c('Resultant of Forces', '', {'Force at 60\xb0': a(50*sin(R(60)), 2), 'Force at 150\xb0': '25'}, table=[['50.0', '270'], ['', '60'], ['', '150']], miss=[['50.0', '270'], ['', '60'], ['', '']], bad=[['50', '270'], ['', '240'], ['', '300']])
c('Constant Acceleration', 'Initial=0; Final=6.0; Time=4.0', {'Average acceleration': '1.5 m s-2'}, work=['steadily', 'draw a tangent'])
c('Constant Acceleration', 'or: driving=500; and braking=200; Mass=100', {'Acceleration a': '3.00 m s-2'}, bad='or: driving=500; Resultant=300; Mass=100')
c('Constant Acceleration', 'Initial=20.0; Final=0; Mass=1200; and braking=6000', {'Displacement s': '40.0 m'})
p('24-3BC 2.1', 'Angular Acceleration', 'Angular speed at start=52.0; Angular speed at end=0; and friction=0.0132; Moment=9.45e-3', {'Angle turned': a(52**2/2/(.0132/9.45e-3), 3, 'rad')})
c('Projectile Motion', 'Launched=at an angle; Launch speed=20.0; Angle=30.0', {'Time to the top': a(10/g, 3, 's'), 'Along, to the top': a(20*cos(R(30))*10/g, 3, 'm')}, miss='Launch speed=20; Angle=30', work=['Lands level'])
c('Projectile Motion', 'Launched=at an angle; Launch speed=20.0; Angle=40.0; Its height=3.00', {'There, going up': a((20*sin(R(40))-sqrt((20*sin(R(40)))**2-6*g))/g, 3, 's'), 'There, coming down': a((20*sin(R(40))+sqrt((20*sin(R(40)))**2-6*g))/g, 3, 's')}, bad='Launched=at an angle; Launch speed=20; Angle=40; Its height=30')
c('Projectile Motion', 'Launched=at an angle; Launch speed=20.0; Angle=40.0; Time to some=0.500', {'Its height': a(10*sin(R(40))-g/8, 3, 'm'), 'Its distance along': a(10*cos(R(40)), 3, 'm')})
c('Projectile Motion', 'Launched=horiz; Launch speed=3.00; Height=0.500; g (or=1.62', {'Time till it lands': a(sqrt(1/1.62), 3, 's')}, work=['1.62'])
c("Newton's Second Law", 'It moves=up (a up); Mass=1000; Acceleration=2.00', {'Pull, thrust or lift': '11800 N'}, work=['No friction'], miss='Mass=1000; Acceleration=2')
c('Momentum, Collisions', 'Mass 1=1.00; Mass 2=4.00; Velocity 1 before=0; Velocity 2 before=0', {'Energy that 1 has': '80 %', 'Energy that 2 has': '20 %'})
c('Momentum, Collisions', 'After it they=move together; Mass 1=2.00; Mass 2=2.00; Velocity 1 before=4.00; Velocity 2 before=0', {'Percentage lost': '50.0 %'})
c('Impulse and Force', 'Mass=0.0500; Velocity before=20.0; Velocity after=10.0; Time=0.0100', {'Average force': '-50.0 N'}, work=['bounces back'])
c('Energy Conservation', 'Height=5.00; Speed at start=0', {'Speed at end': a(sqrt(10*g), 3, 'm s-1')}, work=['No friction'])
c('Beam on Two Supports', 'Length=6.00; Weight=200; Support 1=1.00; Support 2=5.00; Load on=100; Load at=2.00', {'Force of support 2': a((200*2+100)/4, 3, 'N'), 'Force of support 1': a(300-125, 3, 'N')}, zero='Support 2', miss='Length=6; Weight=200', bad='Length=6; Weight=200; Support 1=5; Support 2=1; Load on=100; Load at=2', unit='Length=600 cm; Weight=0.200 kN; Support 1=100 cm; Support 2=500 cm; Load on=0.100 kN; Load at=200 cm')
c('Beam on Two Supports', 'Length=6.00; Weight=200; Support 1=1.00; Support 2=4.00; Load on=600', {'Past support 2 by': a(200/600, 3, 'm')}, work=['about to tip'])
c('Beam on Two Supports', 'Length=6.00; Weight=200; Support 1=1.00; Support 2=5.00', {'Force of support 1': '100 N'}, work=['No load'])
c('Two Wires, One Bar', 'Young modulus, wire 1=200 GPa; Diameter, wire 1=1.00; Young modulus, wire 2=100 GPa; Diameter, wire 2=1.00; Load on=60.0 N; Between=2.00', {'Force 1 / force 2': '2.00', 'Force in wire 1': '40.0 N', 'Force in wire 2': '20.0 N', 'Load from wire 1': a(2/3, 3, 'm')}, work=['stretch the same', 'left out'], zero='Diameter, wire 2', miss='Young modulus, wire 1=200', bad='Load on=-6; Force 1=2')
# Materials
c('Density', 'Shape=tube; Diameter=0.100; Diameter inside=0.0800; Length=1.00; Density=7800', {'Mass': a(7800*pi*(.01-.0064)/4, 3, 'kg')}, bad='Shape=tube; Diameter=0.08; Diameter inside=0.1; Length=1; Density=7800')
c("Springs: Hooke's Law", 'Force=10.0; Stiffness=200', {}, work=['One spring takes'])
c('Young Modulus', 'Diameter=2.00; Force (load)=600; Wires=3', {'Stress': a(200/(pi*1e-6), 3, 'Pa')})
c('Young Modulus', 'Diameter=2.00; Force (load)=600', {'Stress': a(600/(pi*1e-6), 3, 'Pa')}, work=['One wire takes'])
c('Young Modulus', 'Force (load)=600; Breaking=400 MPa; Safety=2.0', {'Stress': '2.0e8 Pa', 'Cross-section area': '3.0e-6 m2'})
# Electricity
c('Potential Divider', 'Supply=12.0; Other=100; Output across=200; Internal=20.0', {'Output voltage': '7.50 V'})
c('Potential Divider', 'Supply=12.0; Other=100; Output across=200; R2 changes=50.0', {'Output voltage': '8.00 V', 'Output then': '4.00 V', 'Change of output': '-4.00 V', 'that, % of the supply': '-33.3 %'}, work=['without internal'])
c('EMF, Internal R', 'Emf=1.50; Internal=0.50; External=2.50', {}, work=['One battery'])
c('Thermistor: B, R, T', 'Resistance at T0=10.0 kohm; Temperature T0=298 K; Temperature T=323 K; Constant=3500', {'Resistance at T': a(1e4*exp(3500*(1/323-1/298)), 3, 'ohm')}, zero='Resistance at T0', miss='Constant=3500', bad='Resistance at T0=-1; Temperature T0=298 K; Temperature T=323 K; Constant=3500')
c('Thermistor: B, R, T', 'Voltage=3.20; Current=12.0 mA', {'Resistance at T': '267 ohm'})
c('Current, V, R, Power', 'Voltage=230; Current=10.0; Time=1.00 h; Energy= kW h', {'Energy': '2.30 kW h'})
# Circular motion, thermal
c('Pendulum and Spring', 'Period=2.00; Amplitude=0.100', {'Maximum speed': a(pi*.1, 3, 'm s-1'), 'Maximum acceleration': a(pi**2*.1, 3, 'm s-2')})
c('Ideal Gas', 'Pressure=3.00e5; Volume=0.0100; Temperature=300 K; Then p=2.00e5', {'Moles let in or out': a(1e3/8.31/300, 3, 'mol')})
c('Heating, Melting', 'Mass=0.500; Specific heat=4.20; Temperature at start=20.0; Temperature at end=30.0', {}, work=['Check the'])
# Fields
c('Moving in a Field', 'Distance at start=1.00e7; Distance at end=2.00e7; Speed at start=8000; Speed at end=6000', {'Mass in the middle': a((8000**2-6000**2)/2/G/(1/1e7-1/2e7), 3, 'kg')})
p('24-P2 6.2', 'Moving in a Field', 'The field=uniform, g; Potential, line=20.0; Those=4.00; Moved=0; Mass moved=2.00', {'Work done on it': '0 J'}, work=['the potential falls'])
c('Moving in a Field', 'The field=uniform, e; Potential, line=20.0; Those=4.00 cm; Moved=1.00 cm; Charge moved=2.00 C', {'Work done on it': '-10.0 J'})
c('Moving in a Field', 'The field=gravity, V; Potential at start=-60; Potential at end=-20; Mass moved=5', {}, work=['Only its two ends'])
c('Point Charges', 'Charge 1=1 e; Charge 2=1 e; Mass of 1=1.673e-27 kg; Mass of 2=1.673e-27 kg', {'Electric / gravity': a(e*e/(4*pi*eps*G*Mp**2), 2)})
c('Uniform Field', 'Voltage=500; Plates=0.0200', {}, work=['The same field all'])
c('Capacitor: Q, V, E', 'Capacitance=100 pF; Voltage=10.0; Dielectric=battery off; Relative=4.00', {'Energy stored': '5.00e-9 J', 'Energy then': '1.25e-9 J', 'Change of energy': '-3.75e-9 J'})
c('Capacitor: Q, V, E', 'Capacitance=100 pF; Voltage=10.0; Dielectric=battery on; Relative=4.00', {'Energy then': '2.00e-8 J'})
c('Capacitor Discharge', 'It is=charging; Resistance=1000; Capacitance=1000; Supply=6.00; Voltage at start=2.00; Voltage then=4.00', {'Time': a(log(2), 3, 's')}, bad='It is=charging; Resistance=1000; Capacitance=1000; Supply=6; Voltage at start=5; Voltage then=4')
c('Capacitor Discharge', 'Gradient=-0.0500; Resistance=1.00e5', {'Time constant': '20.0 s', 'Capacitance': a(20/1e5*1e6, 3, '\xb5F')})
c('Charge in a Field', 'Particle=Proton; Kinetic=7.0 MeV; Voltage across=5000', {'Times across the gap': '1400'})
c('Induced EMF', 'The emf=a rod; Flux density=5.00e-5; Length=0.300; Height=1.00', {'Induced emf': a(5e-5*.3*1/sqrt(2/g), 3, 'V')}, work=['90', 'while it falls'])
c('Induced EMF', 'The emf=a coil; Number=100; Area=2.00e-3; Gradient=0.500; Its speed=0.200', {'Induced emf': '0.0200 V'})
c('Induced EMF', 'Area=2e-3; Flux density at start=0; Flux density at end=0.5; Time=0.1', {}, work=['One turn'])
c('Transformer', 'Primary turns=1000; Secondary turns=50; Primary voltage=230; Secondary current=4.00', {}, work=['No losses'])
c('AC: rms, Oscilloscope', 'One cycle=4.0; Shift=1.0; Phase= \xb0', {'Phase difference': '90 \xb0'})
# Nuclear
c('Half-Life and Decay', 'or gradient=-0.0100', {'Half-life': a(log(2)/.01, 3, 's')})
c('Half-Life and Decay', 'Half-life=10.0; Percentage left=0.25 (0 to 1)', {'Time gone': '20 s'})
c('Count Rate, Dead Time', 'Counts=600; in time (all=300; Background counts=150; in time=600', {'Count rate': '2.00 s-1', 'Rate less background': '1.75 s-1'}, zero='Counts', miss='Counts=600', bad='Counts=-1; in time (all=300', unit='Counts=600; in time (all=5.00 min; Background counts=150; in time=10.0 min')
c('Count Rate, Dead Time', 'Count rate=900; Rate really=1000', {'Dead time': a(100/9e5, 3, 's')})
c('Inverse Square Law', 'Find=power of; Power=60.0; Distance=2.00; Area=0.0100', {'Power on that area': a(60/(16*pi)*.01, 3, 'W')})
# Options
c('Telescope', 'Diameter of the object=1.40e5 km; Distance to it=7.80e8 km', {'Angle without it': a(1.4e5/7.8e8/R(1), 3, '\xb0')})
c('Magnitude, Distance', 'It is=a type 1a; Apparent=10.7', {'Distance': a(10**((10.7+19.3+5)/5), 3, 'pc')})
c('Parallax', 'Distance=4.00', {'Parallax angle': '0.250 arcsec', 'Angle in 6 months': '0.500 arcsec'}, unit='Distance=4.00', zero='Distance', miss='', bad='Distance=-1')
c("Hubble's Law", 'Distance=100', {}, work=['Hubble constant used'])
c('Sound Level in dB', 'Intensity=0.04', {'Intensity level': '106 dB'})
c('Engine Power', 'Area=500; or turns=3000 rev min-1; Turns in=2; Cylinders=4', {'Cycles, each cylinder': '25.0 s-1', 'Indicated power': '5.00e4 W'}, miss='Area=500; or turns=3000 rev min-1; Turns in=2')
c('Engine Power', 'Calorific=36.0 MJ m-3; Fuel=2.00e-3 m3 s-1', {'Input power': '7.20e4 W'}, bad='Calorific=36.0 MJ m-3; Fuel=2.00e-3 kg s-1')
c('Heat Engine, COP', 'It is=a heat pump; or efficiency=50', {'COP': '2'})
c('Falling and Spinning', 'Mass=0.100; Moment=2.00e-5; Radius=5.00 mm; Height=0.500', {'Speed, from rest': a(sqrt(2*.1*g*.5/(.1+2e-5/25e-6)), 3, 'm s-1')}, work=['No friction'], zero='Mass', miss='Mass=0.1', bad='Mass=0.1; Moment=-1; Radius=5; Height=0.5')
c('Speed of Light', 'From=Maxwell', {'Speed of light': '2.9986e8 m s-1'}, work=['agree'])
p('21-3BD 4.2', 'Relativity', 'Speed=0.97 c; Proper length=45', {'Time to cross l0': a(45/.97/C, 2, 's'), 'that, on its own clock': a(45*sqrt(1-.97**2)/.97/C, 2, 's')})
c('Op-Amp', 'Amplifier=a current; Feedback=1.00 Mohm; Current=2.00 \xb5A', {'Output voltage': '-2.00 V'}, work=['flows in'])
c('LC Filter, Q Factor', 'Peak=5.00 mV; Resonant=100; Bandwidth=5.00', {'Read its width at': a(5/sqrt(2), 3, 'mV'), 'Q factor': '20.0'}, work=['0.71 of the peak'])
c('Pulses: Rate, Duty', 'On for=3.00 ms; Off for=2.00 ms', {'Duty cycle': '60.0 %', 'Frequency': '200 Hz'}, zero='On for=0; Off for=0', miss='On for=3', bad='On for=3; Off for=-1', unit='On for=0.00300 s; Off for=0.00200 s')
c('Pulses: Rate, Duty', 'Pulses or=5; in time=4.00', {'Pulses in a minute': '75'})
c('Pulses: Rate, Duty', 'Frequency=1.2', {'Pulses in a minute': '72'}, work=['=60x1.2=72 '])
p('23-P1 2.3', 'Gradient of a Graph', 'x of point 1=0; y of point 1=0; x of point 2=5600; y of point 2=450; Speed there=450', {'Acceleration there': '36.2'})
c('Stationary Waves', 'Node to next=0.0150; Frequency=1.00e10', {'Wave speed': '3.00e8 m s-1'})
c('Test a Relationship', '', {}, table=[['1.00', '2.00'], ['2.00', '4.10']], work=['within 10 % of each'])
c('Transformer', 'Primary turns=1000; Secondary turns=50; Primary voltage=230; Secondary current=4.00', {}, work=['(100 %)'])
c('Work and Efficiency', 'Force=50.0; Distance=4.00', {'Work, useful energy': '200 J'}, work=['to the motion'])
c('Annihilation, Pairs', '', {}, work=['taken at rest'])
c('Inverse Square Law', 'Intensity (or count) 1=100; Distance 1=1.00; Distance 2=2.00', {'Intensity (or count) 2': '25.0'}, work=['Background taken off: 0'])
# Round 3 (June 2018 and two other numbers each)
p('18-P1 1.1', 'Constant Acceleration', 'Initial=17.5; Final=9.75; Time=2.0; Mass=1.8e4', {'Average acceleration': '-3.9 m s-2', 'Average force': '-7.0e4 N'}, work=['steadily', 'draw a tangent'])
c('Constant Acceleration', 'Initial=0; Acceleration=2.00; Time=3.00', {'Final velocity v': '6.00 m s-1'}, work=['straight speed-time line'])
c('Angular Acceleration', 'Angular speed at start=0; Angular speed at end=30.0; Time=6.00; Moment=2.00', {'Average acceleration': '5.00 rad s-2', 'Average torque': '10.0 N m', 'Angle turned': '90.0 rad'}, work=['steadily'])
p('18-P1 25', 'Current, V, R, Power', 'Current=0.64; Time=1.0 min; Charge of each=2', {'Electrons (or ions)': '1.2e20'})
c('Current, V, R, Power', 'Current=0.480; Time=10.0; Charge of each=3', {'Electrons (or ions)': a(4.8/3/e, 3)})
c('Current, V, R, Power', 'Current=0.480; Time=10.0', {'Electrons (or ions)': a(4.8/e, 3)}, work=['Each carries 1 e'])
p('18-P1 4.1', 'Resistivity', 'Resistance=0.25 kohm; Resistivity=4.2e-7; Coiled: how=50; Coiled: coil=8.0', {'Length': '1.3 m', 'Cross-section area': '2.1e-9 m2'})
c('Resistivity', 'Diameter=0.500; Resistivity=1.10e-6; Coiled: how=20; Coiled: coil=30.0', {'Length': a(20*pi*.03, 3, 'm'), 'Resistance': a(1.1e-6*20*pi*.03/(pi*.25e-3**2), 3, 'ohm')})
c('Resistivity', 'Diameter=8.0; Length=1.0; Resistivity=4.2e-7', {}, work=['is that the wire itself?'])
p('18-3BE 3.5', 'AM and FM Bandwidth', 'Highest=20; Whole=1.06 MHz', {'Bandwidth': '40 kHz', 'Stations that fit': '26'}, work=['26 whole stations'])
c('AM and FM Bandwidth', 'Bandwidth=9.0; Whole=100 kHz', {'Stations that fit': '11'})
c('AM and FM Bandwidth', 'Modulation=FM; Highest=15; Frequency=75; Whole=20.5 MHz', {'Stations that fit': '113'})
c('AM and FM Bandwidth', 'Highest=5.0; Stations=30; Whole= kHz', {'Bandwidth': '10 kHz', 'Whole band available': '300 kHz'})
c('% Uncertainty', 'Value=2.5; Percentage uncertainty=0.04', {'Uncertainty (±)': '0.0010'}, work=['A proportion?'])
c('% Uncertainty', 'Value=2.5; Percentage uncertainty=0.04 (0 to 1)', {'Uncertainty (±)': '0.10'})
c('AC: rms, Oscilloscope', 'Peak voltage=325', {'rms voltage': '230 V'}, work=['A sine wave taken'])
c('Young Modulus', 'Diameter=0.300; Length=0.650; Peg it winds=7.02; Peg turned=75 \xb0', {'Extension': a(.00702/2*75*pi/180*1e3, 2, 'mm')}, work=['the extra extension'])
c('Young Modulus', 'Peg it winds=6.00; Peg turned=0.500 rev; Length=1.00; Extension= mm', {'Extension': a(3*pi, 3, 'mm')})
c('de Broglie Wavelength', 'Speed=1.00e6; de Broglie=0.728 nm; Planck=', {'Planck constant': a(Me*1e6*.728e-9, 3, 'J s')})
p('18-P1 2.2', 'de Broglie Wavelength', 'Speed=1.5e7; de Broglie=4.9e-11; Planck=', {'Planck constant': '6.7e-34 J s'})
p('18-3BC 1.4', 'Rotational Energy', 'Moment of inertia=240; Angular speed=1.3; Its I changes=76.5', {'Angular momentum': '310 kg m2 s-1', 'Angular speed then': '4.1 rad s-1'}, work=['No torque from outside'])
c('Rotational Energy', 'Moment of inertia=4.00; Angular speed=2.00; Angular speed then=5.00', {'Its I changes to': '1.60 kg m2', 'Kinetic energy': '8.00 J', 'Kinetic energy then': '20.0 J'})
p('18-3BC 1.2', 'Moment of Inertia', 'The rest=71', {'Moment of inertia': '240 kg m2'}, table=[['2', '5.0', '4.1']], work=['With the rest'])
c('Moment of Inertia', 'The rest=0.500', {'Moment of inertia': '2.50 kg m2'}, table=[['4', '2.00', '0.500']])
c('Count Rate, Dead Time', 'Counts=600; in time (all=300', {'Count rate': '2.00 s-1'}, bad='Counts=600; in time (all=300; Background counts=150')
c('Op-Amp', 'Amplifier=non-inverting; Feedback=90.0; Input Rin=10.0; Gain x=1.00', {'Bandwidth': '100 kHz'})
c('Op-Amp', 'Feedback=200; Input Rin=10.0; Bandwidth=50.0', {'Gain x bandwidth': '1.00 MHz'})
c('Op-Amp', 'Amplifier=difference; Feedback=50.0; Input Rin=10.0; Gain x=2.00', {'Bandwidth': '400 kHz'})
p('18-P2 31', 'E=mc2', 'It is=one event; Mass that=0.23 u; Useful=900; Efficiency=25', {'Events each second': '1.0e20'})
c('E=mc2', 'It is=one event; Energy=200 MeV; Useful=500; Efficiency=40.0', {'Events each second': a(5e8/.4/3.2e-11, 3)})
c('E=mc2', 'It is=one event; Energy=200 MeV; Useful=500', {'Events each second': a(5e8/3.2e-11, 3)}, work=['All the energy used'])
p('18-P2 2.2', 'Zero Field Point', 'Mass or charge 1=46; Distance=120 mm; or this=66 mm', {'Mass or charge 2': '69'}, work=['In the unit you typed'])
c('Zero Field Point', 'Mass or charge 2=9.00; Distance=1.00; It is 0=0.250', {'Mass or charge 1': '1.00'}, bad='Mass or charge 2=9; Distance=1; It is 0=1.5', miss='Mass or charge 2=9; It is 0=0.25')
c('Zero Field Point', 'Find=the potential; Mass or charge 1=4.00; Distance=0.500; It is 0=0.200', {'Mass or charge 2': '-6.00'})

# --- the hunt of December: each fault, with a second one of other numbers
c('Power Lines', 'Power sent=500 kW; Voltage=25; Resistance=20', {'Power delivered': a(500e3-20*20**2, 2, 'W'), 'Power lost in line': '8000 W'})
c('Power Lines', 'Power sent=2.40 MW; Voltage=132 kV; Resistance=35.0', {'Power delivered': a(2.4e6-35*(2.4e6/132e3)**2, 3, 'W')})
c('Power Lines', 'Power delivered=500 kW; Power sent=520 kW', {'Power lost in line': '2.00e4 W', 'Percentage lost': '3.85 %'})
c('Power Lines', 'Power delivered=500 kW; Power sent=520 kW; Voltage=26.0', {'Current in the line': '20.0 A', 'Resistance of line': '50.0 ohm'})
def _sent(O, V, R): return V*V/2/R*(1-sqrt(1-4*O*R/V/V))
c('Power Lines', 'Power delivered=500 kW; Voltage=25; Resistance=20', {'Power sent into line': a(_sent(5e5, 25e3, 20), 2, 'W')}, bad='Power delivered=500 kW; Voltage=5; Resistance=20', zero='Resistance')
c('Power Lines', 'Power delivered=90.0 kW; Voltage=11.0; Resistance=40.0; Efficiency 1=90.0', {'Power sent into line': a(_sent(1e5, 11e3, 40), 3, 'W'), 'Percentage lost': a(100*40*_sent(1e5, 11e3, 40)/11e3**2, 3, '%')})
c('Power Lines', 'Power delivered=499.9 kW; Voltage=20.00; Resistance=200.0', {'Power sent into line': a(_sent(499.9e3, 20e3, 200), 4, 'W')})
c('Power Lines', 'Power delivered=480 kW; Percentage lost=4.00', {'Power sent into line': '5.00e5 W', 'Power lost in line': '2.00e4 W'})
c('Power Lines', 'Power sent=500 kW; Efficiency 1=96.0', {'Power delivered': '4.80e5 W'}, work=['No other loss in the line'])
c("Newton's Second Law", 'It moves=down a slope; The pull=the way; Pull=500; Friction=200; Mass=1200; Slope=5', {'Acceleration': a(g*sin(R(5))+300/1200, 3, 'm s-2')}, bad='It moves=down a slope; Pull=500; Friction=200; Mass=1200; Slope=5')
c("Newton's Second Law", 'It moves=down a slope; The pull=against; Pull=500; Friction=200; Mass=1200; Slope=5', {'Acceleration': a(g*sin(R(5))-700/1200, 2, 'm s-2')})
c("Newton's Second Law", 'It moves=down (; The pull=the way; Pull=40.0; Friction=10.0; Mass=8.00', {'Acceleration': a(g+30/8, 3, 'm s-2')}, bad='It moves=down (; Pull=40; Mass=8')
c("Newton's Second Law", 'It moves=down (; Pull=0; Friction=20.0; Mass=8.00', {'Acceleration': a(g-20/8, 3, 'm s-2')})
c("Newton's Second Law", 'It moves=on the level; Pull=50; Friction=10; Mass=8', {}, work=['acts the way it moves'])
c('Moving in a Field', 'The field=uniform, g; Potential, line=10; Those=1; Moved=6; Mass moved=3', {'Change of potential': '-60 J kg-1', 'Work done on it': '-180 J'}, bad='The field=uniform, g; Potential, line=-10; Those=1; Moved=6')
c('Moving in a Field', 'The field=uniform, g; Potential, line=12; Those=2.0; Moved=-5.0; Mass moved=3.0', {'Change of potential': '30 J kg-1', 'Work done on it': '90 J'}, work=['Moved against'])
c('Moving in a Field', 'The field=uniform, e; Potential, line=50; Those=2.0 cm; Moved=10 cm; Charge moved=2.0 e', {'Change of potential': '-250 V', 'Work done on it': '-8.0e-17 J'})
c('Young Modulus', 'Diameter=0.50; Force (load)=50; Length=2.0; Extension=2.0; Young=180 GPa', {}, bad='Diameter=0.50; Force (load)=50; Length=2.0; Extension=2.0; Young=180 GPa')
c('Young Modulus', 'Diameter=0.40; Force (load)=90; Length=1.5; Extension=3.0; Young=200 GPa', {}, bad='Diameter=0.40; Force (load)=90; Length=1.5; Extension=3.0; Young=200 GPa')
c('Young Modulus', 'Diameter=1.00; Force (load)=628.3; Length=2.00; Extension=1.00; Young=200 GPa', {'Wires that share it': '8'})
c('Exponential, Log-Log', 'The law=y=Ax; A=5; x=1; y=5', {}, bad='The law=y=Ax; A=69.6; x=0; y=155')
c('Exponential, Log-Log', 'The law=y=Ax; Intercept=2; x=10', {}, bad='The law=y=Ax; Intercept=2; x=0; y=7')

# --- the second blind check (June 2017), each fault with other numbers
c('Specific Charge', 'It is=an ion; Charge of ion=-3; Nucleons=16', {'Specific charge': a(-3*e/(16*1.67e-27), 3, 'C kg-1'), 'Charge': '-4.80e-19 C'}, zero='Charge of ion', miss='It is=an ion; Charge of ion=-3', bad='It is=an ion; Charge of ion=-1.5; Nucleons=16')
c('Specific Charge', 'It is=an ion; Charge of ion=-1; Nucleons=35', {'Specific charge': a(-e/(35*1.67e-27), 3, 'C kg-1')})
c('Specific Charge', 'It is=an ion; Charge of ion=2; Nucleons=24', {}, work=['Taken as a positive ion'])
c('Specific Charge', 'It is=another; Charge=-1.60e-19; Mass=9.11e-31', {'Specific charge': a(-e/Me, 3, 'C kg-1')}, unit='It is=another; Charge=-1.00 e; Mass=9.11e-28 g', zero='Charge', bad='Charge=-3 e; Mass=1e-26', work=['points down'])
c('Specific Charge', 'It is=an ion; Specific charge=-5.99e6; Nucleons=16', {'Charge': a(-5.99e6*16*1.67e-27, 3, 'C')})
c('Uniform Field', 'Particle=Another; Mass=2.00e-26; Charge=-2 e; Voltage=500; Plates=0.0200', {'Force on it': a(2*e*25000, 3, 'N')}, work=['Its size is used'], zero='Charge', unit='Particle=Another; Mass=2.00e-23 g; Charge=-3.20e-19 C; Voltage=0.500 kV; Plates=2.00 cm')
c('Uniform Field', 'Particle=Another; Mass=3.00e-26; Charge=-1.60e-19 C; Voltage=200; Plates=0.0100', {'Its acceleration': a(e*2e4/3e-26, 3, 'm s-2')})
# a - charge: its size is used, and the working has that size too; where the sign counts it stays
c('Uniform Field', 'Particle=Another; Mass=3.00e-26; Charge=-1.60e-19 C; Voltage=200; Plates=0.0100 m', {'Force on it': '3.20x10-15 N', 'Energy gained': '3.20x10-17 J', 'Speed from rest': '46200 m s-1'},
  work=['=1.60x10-19x20000=3.2x10-15', '=1.60x10-19x200=3.2x10-17', 'Its size is used'], zero='Charge', unit='Particle=Another; Mass=3.00e-26; Charge=-1 e; Voltage=200; Plates=1.00 cm')     # sqrt(2*3.2e-17/3e-26)
c('Charge in a Field', 'Particle=Another; Mass=3.00e-26; Charge=-1.60e-19 C; Speed=2.00e5; Flux=0.250 T', {'Force on it': '8.00x10-15 N', 'Radius of its circle': '0.150 m'}, work=['=0.250x1.60x10-19x2.00x105=', '{0.250x1.60x10-19}=0.15'])      # 6e-21/4e-20
c('Charge in a Field', 'Particle=Another; Mass=3.00e-26; Charge=-2 e; Speed=2.00e5; Flux=0.250 T', {'Radius of its circle': '0.075 m'}, work=['Q=-2 e=-3.2x10-19 C', '{0.250x3.2x10-19}=0.075'])
c('de Broglie Wavelength', 'Particle=Another; Mass=3.00e-26; Charge=-1.60e-19 C; Accelerated=500', {'Kinetic energy': '8.00x10-17 J', 'de Broglie wavelength': '3.03x10-13 m'}, work=['=1.60x10-19x500='])        # 6.63e-34/sqrt(4.8e-42)
c('Deflected by Plates', 'Particle=Another; Mass=3.00e-26; Charge=-1.60e-19 C; Speed going=2.00e5; Length=0.0500 cm; Voltage=100; Plates=0.0200 cm', {'Field strength': '5.00x105 V m-1', 'Sideways distance': '8.33x10-6 m'}, work=['={1.60x10-19x5x105}/{3.00x10-26}='])       # 2.667e12*(2.5e-9)^2/2
c("Millikan's Oil Drop", 'Charge on=-4.80e-19 C; Mass of the=3.00e-15; Plates=0.0100 mm; Viscosity=1.80e-5; Radius=9.00e-7; Speed rising=1.00e-4', {'Voltage across plates': '1.25 V', 'Charge in e': '3.00'}, work=['={4.80x10-19}/{1.6x10-19}=3'])       # (2.943e-14+3.054e-14)*1e-5/4.8e-19
c('Point Charges', 'Charge 1=-2.00e-9 C; Charge 2=3.00e-9 C; Distance=0.100', {'Force': '-5.40x10-6 N'}, work=['={(-2.00x10-9)x3.00x10-9}/'])
c('Specific Charge', 'It is=another; Charge=-1.60e-19 C; Mass=3.00e-26', {'Specific charge': '-5.33x106 C kg-1'}, work=['={-1.60x10-19}/{3.00x10-26}='])
c("Millikan's Oil Drop", 'Mass=9.80e-16; Charge on it=-4.80e-19; Plates=10.0', {'Voltage across plates': a(9.8e-16*g*.01/4.8e-19, 3, 'V')}, zero='Charge on it')
c('Moments', 'Distances=cm', {'Resultant moment': '0: they balance'}, table=[['R', '6.0', '20', ''], ['P', '4.0', '30', '']], work=['forces must too'])
c('Moments', 'All forces up=10; All forces down=10', {'Resultant moment': '0: they balance'}, table=[['R', '6.0', '0.20', ''], ['P', '4.0', '0.30', '']], work=['left and right balance'])
c('Moments', 'All forces up=12.0; All forces down=9.0', {'Resultant moment': '0: they balance', 'Resultant force, up': '3.0 N'}, table=[['R', '5.0', '0.40', ''], ['P', '8.0', '0.25', '']], work=['Not in equilibrium'])
c('Resistor for an LED', 'Supply=5.0; LED=1.8; Current=20 mA; Resistance there=10', {'Series resistor R': '150 ohm'}, unit='Supply=5000 mV; LED=1800 mV; Current=0.020 A; Resistance there=0.010 kohm', zero='Current', miss='Supply=5; Resistance there=10', bad='Supply=5; LED=4.9; Current=20 mA; Resistance there=10')
c('Resistor for an LED', 'Supply=9.00; LED=2.00; Series=330; Resistance there=20.0; Current= mA', {'Current': '20.0 mA'})
c('Resistor for an LED', 'Supply=5.0; LED=1.8; Current=20 mA; Resistance there=0', {'Series resistor R': '160 ohm'})
c('Resistor for an LED', 'Supply=5.0; LED=1.8; Current=20 mA', {'Series resistor R': '160 ohm'}, work=['No other resistance taken'])
_g = lambda v: 1/sqrt(1-(v/C)**2)
c('Relativity', 'Speed=1.2e7 m s-1; Proper time=1.0 years; Time seen= days', {'Time seen (dilated)': '370 days', 'The clocks differ by': a(365.25*(_g(1.2e7)-1), 2, 'days')}, work=['(365.54'])
c('Relativity', 'Speed=3.0e6 m s-1; Proper time=30 days; Time seen= days', {'Time seen (dilated)': '30 days', 'The clocks differ by': a(30*(_g(3e6)-1), 2, 'days')}, work=['(30.00'])
c('Relativity', 'Speed=6.0e7 m s-1; Proper length=120', {'Length (contracted)': '120 m', 'It is shorter by': a(120*(1-1/_g(6e7)), 2, 'm')}, work=['(117.5'])
c('Relativity', 'Particle=electron; Speed=2.0e8 m s-1', {}, bad='Particle=electron; Speed=30 m s-1')
c('Op-Amp', 'Amplifier=open; V+=1.75; V-=2.00; Supply=5.0; The supply is=+V and 0', {'Output voltage': '0 V'}, bad='Amplifier=open; V+=1.75; V-=2; Supply=5', zero='Supply', miss='Amplifier=open; V+=1.75; V-=2')
c('Op-Amp', 'Amplifier=open; V+=1.75; V-=2.00; Supply=5.0; The supply is=+V and -V', {'Output voltage': '-5.0 V'})
c('Op-Amp', 'Amplifier=open; V+=3.10; V-=2.40; Supply=12.0; The supply is=+V and 0', {'Output voltage': '12.0 V'})
c('Op-Amp', 'Feedback=20; Input Rin=1; Input voltage=0.50; Supply=6.0; The supply is=+V and 0', {'It saturates at': '0 V'}, work=['past the supply'])
c('SHM', 'Amplitude=0.025; Frequency=2.0; Displacement=0; Kinetic energy=54 mJ', {'Potential energy': '0 J', 'Speed there': a(4*pi*.025, 2, 'm s-1')})
c('SHM', 'Amplitude=0.050; Frequency=2.0; Displacement=0; Kinetic energy=62 mJ', {'Potential energy': '0 J', 'Speed there': a(4*pi*.05, 2, 'm s-1')})
c('Potential Divider', 'Supply=12.0; Other=3.00; Output across=1.00', {'Output voltage': '3.00 V', 'Current': '3.00 A'}, work=['I={V}/{R1+R2'])
c('Potential Divider', 'Supply=6.0; Other=2.0; Output across=1.0', {'Output voltage': '2.0 V', 'Current': '2.0 A'}, work=['I={V}/{R1+R2'])
def _z(z, q): return z*(1+sqrt(q/100))/(1-sqrt(q/100)), z*(1-sqrt(q/100))/(1+sqrt(q/100))
c('Ultrasound Reflection', 'Impedance Z1=1.64e6; Percentage reflected=0.0625', {'Z2, the larger': a(_z(1.64e6, .0625)[0], 3, 'kg m-2 s-1'), 'or Z2, the smaller': a(_z(1.64e6, .0625)[1], 3, 'kg m-2 s-1')})
c('Ultrasound Reflection', 'Impedance Z1=1.50e6; Percentage reflected=4.00', {'Z2, the larger': a(_z(1.5e6, 4)[0], 3, 'kg m-2 s-1'), 'or Z2, the smaller': a(_z(1.5e6, 4)[1], 3, 'kg m-2 s-1')}, work=['choose the one'], zero='Impedance Z1', miss='Impedance Z1=1.5e6', bad='Impedance Z1=1.5e6; Percentage reflected=4; Percentage transmitted=90')
c('Ultrasound Reflection', 'Density 2=1060; Speed of sound in 2=1580; Percentage transmitted=99.0', {'Z1, the larger': a(_z(1060*1580, 1)[0], 3, 'kg m-2 s-1'), 'or Z1, the smaller': a(_z(1060*1580, 1)[1], 3, 'kg m-2 s-1')})
for _f, _v, _w in (('Refraction, Critical', 'n of where=58; Angle of incidence=1.5', 'Check the value: n of where it starts=58'), ('Speed in a Material', 'Refractive index=42', 'Check the value: Refractive index=42'),
                   ('Photons', 'Photon energy=1.46', 'Is it in eV, keV, MeV, GeV?'), ('Photons', 'Photon energy=0.511', 'Is it in eV, keV, MeV, GeV?'),
                   ('Gravity: Force, g, V', 'Its mass=1.31e22; Its radius=1190; Height=0', 'Its radius=1190 m. Is it in km'), ('Gravity: Force, g, V', 'Its mass=6.42e23; Its radius=3390; Height=0', 'Is it in km'),
                   ('Orbits, Satellites', 'Planet=the Earth; Height=400', 'Is it in km'), ('Springs: Hooke\'s Law', 'Force=5.0; Extension=125', 'Is it in cm, mm'),
                   ('Lens Equation', 'Focal=15; Lens to object=40', 'Is it in cm'), ('Point Charges', 'Charge 1=5 C; Distance=0.2', 'Is it in mC, \xb5C, nC, pC'),
                   ('Ultrasound Scan', 'Speed=1540; Frequency=3.5 Hz', 'Is it in MHz?')):
    c(_f, _v, {}, work=[_w, 'Check the'])
c('AC: rms, Oscilloscope', 'Mean power=24', {'Peak power': '48 W'}, work=['sine wave'])
c('AC: rms, Oscilloscope', 'Peak voltage=10.0; Resistance=5.00', {'Peak power': '20.0 W'})
c('Test a Relationship', 'Is it=y^2', {'The readings': 'fit', 'Least k': '4.00'}, table=[['1.00', '2.00'], ['4.00', '4.00'], ['9.00', '6.00']], bad=[['0', '1'], ['2', '3']])
c('Gas Before and After', 'The same=volume; Pressure before=1.50e5; Temperature before=300; Pressure after=1.07e5', {'Change of temperature': '-86 K'})
c('Energy Levels', 'Levels=4', {'Different photons': '6'}, zero='Levels', bad='Levels=2.5')
c('Induced EMF', 'Number of turns=50; Diameter=0.040; Flux density at start=0.30; Flux density at end=0; Time=0.20', {'Induced emf': a(50*pi*.02**2*.3/.2, 2, 'V')}, zero='Diameter', miss='Diameter=0.04; Flux density at start=0.3; Time=0.2')

# --- what the check of Physics for Edexcel and OCR A found, and AQA had too
for _f, _v in (('Uniform Field', 'Voltage across=250; Plates=0.0080'), ('Charge in a Field', 'Speed=2.0e6; Flux=0.25'), ('Deflected by Plates', 'Speed=3.0e6; Length=4.0; Voltage across=60; Plates apart=1.5'), ('de Broglie Wavelength', 'Accelerated=450')):
    _p = 'Particle=Another; Mass=%s; Charge=%s; '
    c(_f, _p % ('6.64e-27', '3.2e-19 C') + _v, {}, bad=_p % ('6.64e-27', '3.2e-19') + _v)
c('Uniform Field', 'Particle=Another; Mass=5.0e-27; Charge=0.33; Field strength=2.0e4', {'Force on it': a(.33*e*2e4, 2, 'N')}, bad='Particle=Another; Mass=5.0e-27; Charge=1e-19; Field strength=2.0e4')       # a quark's
c('Uniform Field', 'Particle=Another; Mass=5.0e-27; Charge=-0.67; Field strength=2.0e4', {'Force on it': a(.67*e*2e4, 2, 'N')}, bad='Particle=Another; Mass=5.0e-27; Charge=-3.2e-19; Field strength=2.0e4')
c('Point Charges', 'Charge 1=1.6e-19 C; Charge 2=-1.6e-19 C; Distance=2.0e-10', {'Force': a(-e*e/(4*pi*eps*4e-20), 2, 'N')}, bad='Charge 1=1.6e-19; Charge 2=-1.6e-19; Distance=2.0e-10')      # (the rows start in nC)
c('Moving in a Field', 'The field is=electric, V known; Potential at start=0; Potential at end=250; Charge moved=1 e', {'Work done on it': '4.0e-17 J'}, bad='The field is=electric, V known; Potential at start=0; Potential at end=250; Charge moved=1.6e-19 e')
_r = [['R', '1', '239.0522'], ['R', '1', '1.0087'], ['P', '1', '133.9054'], ['P', '1', '102.9266']]
c('Energy of a Reaction', '', {'Energy released': a((239.0522-133.9054-102.9266-2*1.0087)*931.5, 3, 'MeV')}, table=_r + [['P', '3', '1.0087']], bad=_r)                    # the neutrons left out
c('Energy of a Reaction', '', {'Energy released': a((1.00867-1.00728-.00055)*931.5, 3, 'MeV')}, table=[['R', '1', '1.00867'], ['P', '1', '1.00728'], ['P', '1', '0.00055']], bad=[['R', '1', '2.0141'], ['R', '1', '20.141'], ['P', '1', '3.0160'], ['P', '1', '1.0087']])
c('Energy of a Reaction', '', {'Energy released': a((26*1.00728+30*1.00867-55.92068)*931.5, 3, 'MeV')}, table=[['R', '26', '1.00728'], ['R', '30', '1.00867'], ['P', '1', '55.92068']])       # a nucleus put together: far more, and right
c('Energy of a Reaction', '', {'Energy released': a((2*1.00728-2.01355-.00055)*931.5, 3, 'MeV')}, table=[['R', '2', '1.00728'], ['P', '1', '2.01355'], ['P', '1', '0.00055']])                 # a positron (the neutrino has no mass)
c('Energy of a Reaction', 'The table=masses in kg', {'Energy released': '17.7 MeV'}, table=[['R', '1', '3.3436e-27'], ['R', '1', '5.0074e-27'], ['P', '1', '6.6447e-27'], ['P', '1', '1.6749e-27']], bad=[['R', '1', '3.3436e-27'], ['R', '1', '5.0074e-27'], ['P', '1', '6.6447e-27']])
c('Energy of a Reaction', 'The table=binding', {'Energy released': a(134*8.4+103*8.5-239*7.56, 3, 'MeV')}, table=[['R', '239', '7.56'], ['P', '134', '8.4'], ['P', '103', '8.5']], bad=[['R', '1', '7.56'], ['P', '134', '8.4'], ['P', '103', '8.5']])
c('Energy of a Reaction', 'Energy=3.27', {'Mass': a(2*2.0141-3.27/931.5-1.0087, 5, 'u')}, table=[['R', '2', '2.0141'], ['P', '1', ''], ['P', '1', '1.0087']])                                # as many decimals as the table has
c('Annihilation, Pairs', 'Energy of a photon=0.511', {'KE of each particle': '0 MeV', 'Its frequency': a(.511*1.6e-13/h, 3, 'Hz')}, work=['just the rest energy'], bad='Energy of a photon=0.42')
c('Annihilation, Pairs', 'It is=Pair; Energy of a photon=1.02', {'KE of each particle': '0 MeV', 'Its frequency': a(1.02*1.6e-13/h, 3, 'Hz')}, bad='It is=Pair; Energy of a photon=0.98')
c('Annihilation, Pairs', 'It is=Pair; Its wavelength=1.22e-12', {'KE of each particle': '0 MeV'})
c('Annihilation, Pairs', 'It is=Pair; Energy of a photon=3.00', {'KE of each particle': a(1.5-.510999, 2, 'MeV')})
c('Mean of Readings', 'Use=Root', {'Root mean square': a(sqrt((36+4+16)/3), 2)}, table=[['-6.0'], ['2.0'], ['-4.0']], work=['{(-6)^{2}+2^{2}+(-4)^{2}}'])
c('Mean of Readings', '', {'Mean': '-0.30'}, table=[['0.5'], ['-1.1'], ['-0.3']], work=['{0.5+(-1.1)+(-0.3)}', '{0.5-(-1.1)}'])
c('Area Under a Graph', '', {'Area under the line': '-9.0'}, table=[['0', '-1.0'], ['3.0', '-5.0']], work=['{-1+(-5)}/{2}'])
c('Two Stars Compared', 'Radius of star 1=3.0e9; Temperature of star 1=4000; Radius of star 2=1.5e9; Temperature of star 2=4000', {'Power 1 / power 2': '4.0'}, work=['(r1/r2)^{2}'])
c('Capacitor Discharge', 'It is=charging; Resistance=2.0e4; Capacitance=50; Time=1.5; Voltage then=4.8', {'Supply voltage': a(4.8/(1-exp(-1.5)), 2, 'V')})
c('Capacitor Discharge', 'It is=charging; Resistance=2.0e4; Capacitance=50; Time=1.5; Voltage at start=1.0; Voltage then=4.8', {'Supply voltage': a((4.8-exp(-1.5))/(1-exp(-1.5)), 2, 'V')}, bad='It is=charging; Voltage at start=5; Voltage then=4.8')
c('Capacitor Discharge', 'Gradient=0.040; Capacitance=220', {'Time constant': '25 s'}, work=['gradient is -'])
c('Half-Life and Decay', 'or gradient=0.0125', {'Half-life': a(log(2)/.0125, 3, 's')}, work=['gradient is -'])
c('Binding Energy', 'Protons=20; Nucleons=40; The mass=the nucleus; Mass=39.95162', {'Binding energy': a((20*1.00728+20*1.00867-39.95162)*931.5, 5, 'MeV')}, work=['20x1.00728+(40-20)x1.00867-39.95162'])
c('Exponential, Log-Log', 'The law=y=Ax; A=3.0; k=2.0; x=4.0', {'y': '48'}, bad='The law=y=Ax; A=3.0; k=2.0; x=-4.0')
c('Doppler, Red Shift', 'Wavelength in the lab=486.1; Wavelength seen=489.4', {'Red shift z': a(3.3/486.1, 3), 'Speed away': a(3.3/486.1*C, 3, 'm s-1')})
c('Doppler, Red Shift', 'Wavelength in the lab=486.1; Red=0.00679', {'Wavelength seen': '489.4 nm'})

# --- Edexcel and OCR A. Their own cases, with their values worked out, are in v210phys_check.py. And where a form differs from AQA's only in its
# name and letters, AQA's cases again (what they expect is worked out above); the lines of the working have the board's letters and are left out.
import v210phys_check
CASES += v210phys_check.CASES
# what the independent check found: more of the same, own numbers
c('SHM', 'It starts=in the; Maximum speed=0.300; Frequency=0.500; Acceleration there=0.200', {'Time t': a(1+asin(.2/.3/pi)/pi, 3, 's'), 'Displacement': a(-.2/pi**2, 3, 'm')}, work=['after half a swing'], board='OCR')
c('SHM', 'It starts=in the; Amplitude=0.0800; Period=2.40; Displacement=-0.0800', {'Time t': '1.80 s', 'Speed there': '0 m s-1'}, bad='It starts=in the; Amplitude=0.0800; Period=2.40; Displacement=-0.0900', board='Edexcel')
c('EMF, Internal R', 'Cells=two, opp; Emf=9.0; Emf of the second=9.0; Internal=1; Resistance in it=1; External=2', {'Current': '0 A', 'Terminal pd': '9.0 V'}, bad='Cells=two, opp; Emf=6.0; Emf of the second=9.0; Internal=1; Resistance in it=1; External=2', board='OCR')
c('Collisions in 2D', 'Known after it=they stick; Mass 1=0.50; Speed of 1 before=1.2; Mass 2=0.30; Speed of 2 before=2.0; Direction of 2 before=180', {'Speed together': '0 m s-1'}, bad='Known after it=they stick; Mass 1=0.50; Speed of 1 before=0; Mass 2=0.30; Speed of 2 before=0', board='Edexcel')
c('Charge in a Field', 'Particle=Proton; Speed=2.00e6; Radius of its circle=2.50 cm; Angle to the field=45.0; Flux density= T', {'Flux density': a(1.67e-27*2e6*sin(pi/4)/1.6e-19/.025, 3, 'T')}, board='Edexcel')
c('Charge in a Field', 'Particle=Electron; Flux density=0.500; Radius of its circle=1.20; Angle to the field=30.0', {'Momentum': a(.5*1.6e-19*1.2/.5, 3, 'kg m s-1')}, work=['only its momentum here'], board='Edexcel')
c('Binding Energy', 'Protons Z=26; Nucleons A=56; The mass is of=the nucleus; Mass=9.2880e-26 kg; Mass of a proton=1.67262e-27 kg; Mass of a neutron=1.67493e-27 kg', {'Mass deficit': a(26*1.67262e-27+30*1.67493e-27-9.288e-26, 3, 'kg')}, miss='Protons Z=26; Nucleons A=56; The mass is of=the nucleus; Mass=9.2880e-26 kg', board='Edexcel')
c('Pulse-Echo', 'Speed of the wave=3e8; Time there and back=40.0', {'Distance to it': '6.00e3 m'}, bad='Speed of the wave=4e8; Time there and back=40.0', board='Edexcel')
c('Energy of a Reaction', 'The table has=BE per', {'Energy released': a(141*8.33+92*8.51-235*7.59, 3, 'MeV')}, table=[['R', '235', '7.59'], ['P', '141', '8.33'], ['P', '92', '8.51']], bad=[['R', '235', '7.59'], ['P', '141', '8.33'], ['P', '9', '8.51']], board=['Edexcel', 'OCR'])
c('% Uncertainty', 'Value=5.00; Uncertainty=0.05', {'Percentage uncertainty': '1 %'}, work=['repeatable, if from repeats'], board='Edexcel')
c('Graphs: Circuits', 'Graph=V against I; Gradient=0.50; Intercept on V=1.5', {'Internal resistance': '0.50 ohm', 'Emf': '1.5 V'}, work=['The gradient is -r'], board='OCR')
c('Graphs: Gas and Decay', 'Graph=ln count; Gradient=0.50', {'Thickness that halves it': '1.4 m'}, work=["gradient is -"], board='Edexcel')
c('Graphs: Waves', 'Graph=KE(max); Gradient=6.6e-34; Intercept on Ek=2.1', {'Work function phi': '2.1 eV'}, work=['The intercept is -'], board='OCR')
AGAIN = """% Uncertainty; Combine Uncertainties; Area Under a Graph; Change, %, Ratio; Proportional, Powers; Test a Relationship; Exponential, Log-Log
Photons; Photoelectric Effect; Energy Levels; Wave Speed and Phase; Double Slit; Two Sources: Path; Diffraction Grating; Refraction, Critical; Speed in a Material
Components; Resultant of Forces; Moments; Beam on Two Supports; Constant Acceleration; Projectile Motion; Newton's Second Law; Momentum, Collisions; Impulse and Force
Kinetic Energy; Energy Conservation; Work and Efficiency; Density; Pressure; Two Wires, One Bar; Current, V, R, Power; Resistivity; Resistors Together; Potential Divider
Thermistor: B, R, T; EMF: Two Readings; Resistor for an LED; Circular Motion; Banked, Vertical; SHM; Heating, Melting; Mixing Hot and Cold; Gas Before and After
Moving in a Field; Two Orbits Compared; Zero Field Point; Point Charges; Closest Approach; Capacitor Discharge; Force on a Wire; Velocity Selector; Flux and Linkage
Induced EMF; Rotating Coil; Half-Life and Decay; E=mc2"""
for _b, _more in (('Edexcel', "Stationary Waves; Springs: Hooke's Law; Young Modulus; Pendulum and Spring; Charge in a Field; AC: rms, Oscilloscope; Doppler, Red Shift"),
                  ('OCR', """Mean of Readings; Gradient of a Graph; de Broglie Wavelength; Ideal Gas; Speed of Molecules; Uniform Field; Deflected by Plates; Capacitor: Q, V, E; Plate Capacitor
Transformer; Power Lines; Parallax; Ultrasound Reflection; Ultrasound Scan; X-ray Tube""")):
    _again = (AGAIN + '; ' + _more).replace('\n', '; ').split('; ')
    for _f, _v, _want, _m in [x for x in CASES if x[0] in _again and 'board' not in x[3]]:
        _more = {k: v for k, v in _m.items() if k not in ('paper', 'work') and 'Earths' not in str(v)}
        if any('Check the' in x for x in _m.get('work', [])): _more['work'] = ['Check the']
        CASES.append(('Standing Waves' if _b == 'Edexcel' and _f == 'Stationary Waves' else _f, _v, _want, dict(_more, board=_b)))
BOARD_WORDS = {
    'Edexcel': {'stokes law': 'Viscosity, Stokes', 'terminal velocity': 'Viscosity, Stokes', 'upthrust': 'Upthrust, Floating', 'archimedes': 'Upthrust, Floating', 'drift velocity': 'Drift Velocity', 'number density': 'Drift Velocity', 'standing wave': 'Standing Waves', 'black body': 'Black Body Radiation', 'background radiation': 'Background Count', 'trigonometric parallax': 'Parallax', 'power of a lens': 'Lens Equation', 'converging lens': 'Lens Equation', 'thin lenses': 'Lenses in Contact', 'pulse echo': 'Pulse-Echo', 'intensity of radiation': 'Intensity', 'inverse square': 'Intensity', 'mass deficit': 'Binding Energy', 'potentiometer': 'Potentiometer Wire', 'kirchhoff': 'EMF, Internal R', 'base units': 'Base Units', 'gradient': 'Gradient of a Graph', 'half thickness': 'Gamma Absorption', 'recoil angle': 'Collisions in 2D', 'boltzmann': 'Ideal Gas', 'fusion': 'Energy of a Reaction', 'pair production': 'Annihilation, Pairs'},
    'OCR': {'stopping distance': 'Stopping Distance', 'thinking distance': 'Stopping Distance', 'capacitors in series': 'Capacitors Together', 'mean drift velocity': 'Drift Velocity', 'upthrust': 'Upthrust, Floating', 'closed tube': 'Stationary Waves', 'end correction': 'Stationary Waves', 'oscilloscope': 'Oscilloscope', 'time base': 'Oscilloscope', 'attenuation': 'X-ray Attenuation', 'doppler ultrasound': 'Ultrasound Doppler', 'acoustic impedance': 'Ultrasound Reflection', 'intensity': 'Intensity', 'kilowatt hour cost': 'Current, V, R, Power', 'force constant': "Springs: Hooke's Law", 'ultimate tensile strength': 'Young Modulus', 'luminosity': 'Star: Wien and Stefan', 'mass defect': 'Binding Energy', 'base units': 'Base Units', 'kirchhoff': 'EMF, Internal R', 'background count': 'Background Count', 'fission': 'Energy of a Reaction', 'two dimensions': 'Collisions in 2D', 'parsec': 'Parallax'}}
WORDS = {'mev': 'Kinetic Energy', 'kilowatt hour': 'Current, V, R, Power', 'mica': 'Capacitor: Q, V, E', 'core cladding': 'Refraction, Critical', 'spacecraft': 'Moving in a Field', 'oven': 'Speed of Molecules', 'deceleration': 'Constant Acceleration',
 'electrostatic': 'Point Charges', 'efficient': 'Work and Efficiency', 'tritium': 'Activity', 'pellet': 'E=mc2', 'supernova': 'Magnitude, Distance', 'mosfet': 'Current, V, R, Power', 'protractor': '% Uncertainty', 'moment of inertia': 'Rotational Energy',
 'stationary waves': 'Stationary Waves', 'de broglie': 'de Broglie Wavelength', 'duty cycle': 'Pulses: Rate, Duty', 'parallax': 'Parallax', 'light intensity': 'Inverse Square Law', 'count rate': 'Count Rate, Dead Time', 'dead time': 'Count Rate, Dead Time',
 'heart rate': 'Pulses: Rate, Duty', 'thermistor': 'Thermistor: B, R, T', 'tensions': 'Resultant of Forces', 'percentage change': 'Change, %, Ratio', 'root mean square': 'Mean of Readings', 'area under': 'Area Under a Graph', 'yoyo': 'Falling and Spinning',
 'maxwell': 'Speed of Light', 'pillars': 'Beam on Two Supports', 'ldr': 'Potential Divider', 'dielectric': 'Capacitor: Q, V, E', 'search coil': 'Flux and Linkage', 'photodiode': 'Op-Amp', 'kilobytes': 'Digital Sampling'}
# the specification's terms: each is among the first three science rows of HOME's search
TERMS = """Specific Charge: specific charge, charge to mass ratio, ion
Nuclide After Decays: alpha decay, beta decay, proton number, nucleon number, isotope, electron capture, neutron number, beta plus
Photons: photon, photon energy, planck constant, laser power, light emitting diode, photon momentum, photons per second
Photoelectric Effect: photoelectric effect, work function, threshold frequency, stopping potential, photoelectron, maximum kinetic energy
Energy Levels: energy level, excitation, ionisation, ionisation energy, ground state, line spectrum, fluorescent tube, excited state, discrete energy levels
de Broglie Wavelength: de broglie, electron diffraction, wave particle duality, matter wave, electron microscope, de broglie wavelength
Annihilation, Pairs: annihilation, pair production, positron, antiparticle, rest energy
Wave Speed and Phase: wave speed, frequency, wavelength, period, phase difference, progressive wave, speed of sound, longitudinal wave, transverse wave
Stationary Waves: stationary wave, standing wave, first harmonic, harmonic, node, antinode, violin, guitar string, mass per unit length, string, superposition
Double Slit: double slit, fringe spacing, fringe width, interference, slit separation, young double slit
Two Sources: Path: path difference, coherent, coherence, constructive interference, destructive interference, two loudspeakers
Diffraction Grating: diffraction grating, diffraction, lines per mm, order, grating spacing
Refraction, Critical: critical angle, refraction, refractive index, total internal reflection, optical fibre, snell law, angle of incidence, cladding, prism
Speed in a Material: refractive index speed, speed of light in glass, material dispersion, modal dispersion
Components: resolving, components of a force, vector, scalar, horizontal component, ramp, inclined plane
Resultant of Forces: resultant force, equilibrium, coplanar forces, triangle of forces, tension, suspended
Moments: moment, principle of moments, couple, centre of mass, pivot, torque of a couple, lever
Beam on Two Supports: beam, supports, plank, bridge, trestle
Constant Acceleration: suvat, uniform acceleration, displacement, velocity, acceleration, free fall, stopping distance, braking distance, acceleration due to gravity, equations of motion, instantaneous velocity
Projectile Motion: projectile, projectile motion, range, trajectory, horizontal velocity
Newton's Second Law: newton second law, trucks, friction, drag, lift, thrust, rocket, lorry, terminal speed
Momentum, Collisions: momentum, conservation of momentum, linear momentum, elastic collision, inelastic collision, explosion, recoil, collision
Impulse and Force: impulse, rate of change of momentum, impact, contact time, bounce
Kinetic Energy: kinetic energy, mev
Energy Conservation: conservation of energy, gravitational potential energy, potential energy, acrobat, roller coaster
Work and Efficiency: work done, power, efficiency, crane, motor, lift motor, useful power
Density: density, cylinder, volume
Pressure: pressure, liquid pressure
Springs: Hooke's Law: hooke law, spring constant, stiffness, extension, elastic limit, elastic strain energy, limit of proportionality, energy stored in a spring
Young Modulus: young modulus, tensile stress, tensile strain, breaking stress, stress strain graph, cross section, cross sectional area, plastic deformation, brittle, stress, strain
Current, V, R, Power: current, charge, potential difference, resistance, ohm law, electrical power, electrical energy, number of electrons, voltage, charge carriers
Resistivity: resistivity, superconductor, length of wire, diameter of wire, coil of wire, turns of wire, critical temperature
Resistors Together: resistors in series, resistors in parallel, total resistance, combined resistance, circuit
Potential Divider: potential divider, variable resistor, light dependent resistor, ldr, output voltage, potentiometer
Thermistor: B, R, T: thermistor
EMF, Internal R: emf, electromotive force, internal resistance, terminal pd, lost volts, cells in parallel, battery
EMF: Two Readings: two readings
Circular Motion: circular motion, centripetal force, centripetal acceleration, angular speed, radian, turntable
Banked, Vertical: banked track, vertical circle, loop the loop
SHM: amplitude, simple harmonic motion, shm, oscillation, maximum acceleration, maximum speed, angular frequency
Pendulum and Spring: simple pendulum, pendulum, mass spring system, resonance, natural frequency
Heating, Melting: specific heat capacity, latent heat, latent heat of fusion, latent heat of vaporisation, temperature rise, internal energy, boiling, immersion heater
Mixing Hot and Cold: mixing, final temperature, thermal equilibrium
Ideal Gas: ideal gas, molar gas constant, boltzmann constant, boltzmann, avogadro constant, moles of gas, molar mass, molecular mass, number of molecules
Gas Before and After: boyle law, charles law, pressure law, absolute zero, gas laws
Speed of Molecules: kinetic theory, root mean square speed, mean square speed, mean kinetic energy, brownian motion, crms, average molecular kinetic energy
Gravity: Force, g, V: gravitational field strength, newton law of gravitation, gravitational potential, escape velocity, gravitational force, mass of the earth, gravitational constant
Moving in a Field: gravitational potential difference, equipotential, work done moving a mass, equipotential surface
Orbits, Satellites: satellite, geostationary orbit, orbital period, geosynchronous, total energy of a satellite, orbit, low orbit
Two Orbits Compared: kepler third law, kepler
Zero Field Point: resultant electric field strength, neutral point, zero field, null point
Point Charges: coulomb law, point charge, electric field strength, electric potential, electrostatic force, permittivity of free space, radial field
Closest Approach: closest approach, distance of closest approach, rutherford scattering, alpha scattering
Uniform Field: uniform field, parallel plates, field between plates, uniform electric field
Deflected by Plates: deflection, electron beam
Capacitor: Q, V, E: capacitor, capacitance, energy stored by a capacitor
Plate Capacitor: relative permittivity, dielectric, dielectric constant, parallel plate capacitor
Capacitor Discharge: time constant, capacitor discharge, capacitor charging, time to halve, rc circuit
Force on a Wire: magnetic flux density, force on a wire, force on a current carrying wire, magnetic force, tesla, left hand rule, top pan balance
Charge in a Field: cyclotron, force on a moving charge, circular path, mass spectrometer, moving charge
Velocity Selector: velocity selector, crossed fields
Flux and Linkage: magnetic flux, flux linkage, search coil, weber
Induced EMF: electromagnetic induction, faraday law, lenz law, induced emf, rate of change of flux
Rotating Coil: rotating coil, generator, alternator, peak emf
AC: rms, Oscilloscope: alternating current, rms voltage, peak voltage, oscilloscope, time base, peak to peak, root mean square, mains electricity
Transformer: transformer, turns ratio, eddy currents, transformer efficiency, step up transformer
Power Lines: transmission lines, power loss, national grid, transmission of electrical power
Half-Life and Decay: half life, radioactive decay, exponential decay, carbon dating, radioactive dating
Activity: activity, decay constant, becquerel
Count Rate, Dead Time: count rate, background radiation, background count, dead time, corrected count rate, geiger
Inverse Square Law: inverse square, inverse square law, gamma radiation, intensity
Nuclear Radius: nuclear radius, radius of nucleus, nuclear density
Binding Energy: binding energy, mass defect, binding energy per nucleon, atomic mass unit
Energy of a Reaction: nuclear fission, nuclear fusion, fission, fusion, energy released
E=mc2: mass energy, mass lost, energy mass equivalence, nuclear reactor, fission reactor
Telescope: telescope, astronomical telescope, angular magnification, refracting telescope, eyepiece, objective lens
Telescope Resolution: rayleigh criterion, minimum angular resolution, collecting power, resolving power, aperture, cassegrain
Magnitude, Distance: absolute magnitude, apparent magnitude, parsec, light year, supernova, standard candle, hipparcos scale
Parallax: parallax, astronomical unit
Brightness of Stars: brightness, brightness of stars
Star: Wien and Stefan: wien displacement law, stefan law, black body, black body radiation, power output of a star, luminosity, peak wavelength
Two Stars Compared: compare stars
Doppler, Red Shift: doppler effect, red shift, blue shift, spectral lines
Hubble's Law: hubble law, hubble constant, age of the universe, big bang, quasar, expansion of the universe
Binary Star's Orbit: binary star, eclipsing binary, exoplanet, radial velocity
Black Hole: black hole, event horizon, schwarzschild radius
Lens Equation: lens equation, power of a lens, focal length, magnification, converging lens, diverging lens, real image, lens
Glasses for an Eye: myopia, hypermetropia, short sight, long sight, near point, far point, correcting lens
Sound Level in dB: intensity level, sound intensity, decibel, threshold of hearing, dba scale, hearing
Ultrasound Reflection: acoustic impedance, intensity reflection coefficient, impedance, coupling gel
Ultrasound Scan: ultrasound, ultrasound scan, a scan, b scan
X-ray Absorption: attenuation coefficient, linear attenuation coefficient, half value thickness, mass attenuation coefficient, absorption
X-ray Tube: x ray tube, anode voltage, maximum photon energy, x ray
Effective Half-Life: effective half life, biological half life, physical half life, radioactive tracer
Angular Acceleration: angular acceleration, angular displacement, angular velocity, flywheel acceleration, rotational motion
Rotational Energy: rotational kinetic energy, angular momentum, flywheel, torque, rotational dynamics, energy stored in a flywheel
Falling and Spinning: rolling, yoyo
Angular Impulse: angular impulse
Moment of Inertia: moment of inertia, point masses
Joined Flywheels: conservation of angular momentum, clutch, ice skater
First Law: first law of thermodynamics, work done by a gas, constant pressure, thermodynamics, isobaric, first law
Adiabatic, Isothermal: adiabatic, isothermal, adiabatic change, compression ratio
Engine Power: indicated power, brake power, calorific value, friction power, thermal efficiency, mechanical efficiency, indicator diagram, four stroke, diesel engine, petrol engine, overall efficiency, input power
Heat Engine, COP: heat engine, coefficient of performance, refrigerator, heat pump, maximum theoretical efficiency, second law of thermodynamics
Electron's e/m: cathode rays, thermionic emission, specific charge of the electron, electron gun, fine beam tube
Millikan's Oil Drop: millikan, oil drop, viscosity, stokes law, viscous drag, quantisation of charge
Relativity: special relativity, time dilation, length contraction, proper time, proper length, relativistic mass, muon, muon decay, bertozzi, relativistic kinetic energy
Speed of Light: fizeau, maxwell, electromagnetic waves, permeability of free space, speed of light
Op-Amp: operational amplifier, op amp, inverting amplifier, non inverting amplifier, summing amplifier, difference amplifier, comparator, open loop gain, gain bandwidth, voltage gain, photodiode
Pulses: Rate, Duty: duty cycle, astable, mark space ratio, clock frequency, pulse rate, square wave
LC Filter, Q Factor: resonant frequency, inductance, inductor, q factor, tuned circuit
Digital Sampling: sampling rate, quantisation, bit rate, pulse code modulation, bits per sample, digital signal, analogue to digital
AM and FM Bandwidth: amplitude modulation, frequency modulation, bandwidth, carrier wave, fm, am
% Uncertainty: percentage uncertainty, absolute uncertainty, resolution of an instrument, percentage difference, random error, fractional uncertainty
Mean of Readings: repeat readings, mean of readings, anomalous result
Combine Uncertainties: combining uncertainties, combined uncertainty
Gradient of a Graph: gradient, line of best fit, worst line, intercept, tangent to a curve
Area Under a Graph: area under a graph, area under curve, counting squares
Exponential, Log-Log: log log graph, power law, logarithmic graph
Resistivity: wire wound in turns
Young Modulus: tuning peg
Rotational Energy: moment of inertia changes
E=mc2: fission events"""

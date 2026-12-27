"""Biology's cases for scitest.py (sci_chem_cases.py says how they are written). paper= is a part of a real AQA A-level Biology
paper (7402, June 2019 to 2024) and what its mark scheme accepts; the other values are worked by hand, the sum beside them.
OPTIONS: scitest checks that every option of every choice is tried."""
SUBJECT = 'Biology'
OPTIONS = True
CASES = [
 # forms that had few cases: the values are from scipy, or from a sum outside the form (hunt of December)
 ('Compare % of Totals', 'Total of A=418.0; % of it=54.0; Total of B=833.0; % of that=45.0', {'In A': '225.7', 'In B': '374.9', 'Difference': '149'}, {}),
 ('Compare % of Totals', 'Total of A=467.0; % of it=57.0; Total of B=183.0; % of that=50.0', {'In A': '266.2', 'In B': '91.50', 'Difference': '175'}, {}),
 ('Compare % of Totals', 'Total of A=574.0; % of it=76.0; Total of B=103.0; % of that=30.0', {'In A': '436.2', 'In B': '30.90', 'Difference': '405'}, {}),
 ('Compare % of Totals', 'Total of A=99.8; % of it=77.0; Total of B=630.0; % of that=5.9', {'In A': '76.85', 'In B': '37.17', 'Difference': '39.7'}, {}),
 ('Compare % of Totals', 'Total of A=884.0; % of it=92.0; Total of B=595.0; % of that=59.0', {'In A': '813.3', 'In B': '351.1', 'Difference': '462'}, {}),
 ('Compare % of Totals', 'Total of A=159.0; % of it=3.4; Total of B=485.0; % of that=7.5', {'In A': '5.406', 'In B': '36.38', 'Difference': '31.0'}, {}),
 ('Allele Frequencies', 'Number with AA=6; Number with Aa=11; Number with aa=75', {'Allele A, p': '0.125', 'Allele a, q': '0.875', 'Expected AA': '1.438', 'Expected Aa': '20.13', 'Expected aa': '70.44'}, {}),
 ('Hardy-Weinberg', 'Number with AA=6; Number with Aa=11; Number with aa=75', {'Allele A, p': '0.125', 'Allele a, q': '0.875', 'Expected AA': '1.438', 'Expected Aa': '20.13', 'Expected aa': '70.44'}, {}),
 ('Allele Frequencies', 'Number with AA=16; Number with Aa=54; Number with aa=16', {'Allele A, p': '0.500', 'Allele a, q': '0.500', 'Expected AA': '21.50', 'Expected Aa': '43.00', 'Expected aa': '21.50'}, {}),
 ('Hardy-Weinberg', 'Number with AA=16; Number with Aa=54; Number with aa=16', {'Allele A, p': '0.500', 'Allele a, q': '0.500', 'Expected AA': '21.50', 'Expected Aa': '43.00', 'Expected aa': '21.50'}, {}),
 ('Allele Frequencies', 'Number with AA=40; Number with Aa=52; Number with aa=11', {'Allele A, p': '0.641', 'Allele a, q': '0.359', 'Expected AA': '42.29', 'Expected Aa': '47.42', 'Expected aa': '13.29'}, {}),
 ('Hardy-Weinberg', 'Number with AA=40; Number with Aa=52; Number with aa=11', {'Allele A, p': '0.641', 'Allele a, q': '0.359', 'Expected AA': '42.29', 'Expected Aa': '47.42', 'Expected aa': '13.29'}, {}),
 ('Allele Frequencies', 'Number with AA=5; Number with Aa=90; Number with aa=3', {'Allele A, p': '0.510', 'Allele a, q': '0.490', 'Expected AA': '25.51', 'Expected Aa': '48.98', 'Expected aa': '23.51'}, {}),
 ('Hardy-Weinberg', 'Number with AA=5; Number with Aa=90; Number with aa=3', {'Allele A, p': '0.510', 'Allele a, q': '0.490', 'Expected AA': '25.51', 'Expected Aa': '48.98', 'Expected aa': '23.51'}, {}),
 ('Allele Frequencies', 'Number with AA=30; Number with Aa=29; Number with aa=9', {'Allele A, p': '0.654', 'Allele a, q': '0.346', 'Expected AA': '29.12', 'Expected Aa': '30.76', 'Expected aa': '8.121'}, {}),
 ('Hardy-Weinberg', 'Number with AA=30; Number with Aa=29; Number with aa=9', {'Allele A, p': '0.654', 'Allele a, q': '0.346', 'Expected AA': '29.12', 'Expected Aa': '30.76', 'Expected aa': '8.121'}, {}),
 ('Allele Frequencies', 'Number with AA=63; Number with Aa=51; Number with aa=53', {'Allele A, p': '0.530', 'Allele a, q': '0.470', 'Expected AA': '46.90', 'Expected Aa': '83.20', 'Expected aa': '36.90'}, {}),
 ('Hardy-Weinberg', 'Number with AA=63; Number with Aa=51; Number with aa=53', {'Allele A, p': '0.530', 'Allele a, q': '0.470', 'Expected AA': '46.90', 'Expected Aa': '83.20', 'Expected aa': '36.90'}, {}),
 ('Generations, x Number', 'Number in the first=58; Each one produces=4; Fraction that breed=1/2; Which generation=6', {'Number in it': '1856'}, {}),
 ('Generations, x Number', 'Number in the first=85; Each one produces=8; Fraction that breed=1/2; Which generation=4', {'Number in it': '5440'}, {}),
 ('Generations, x Number', 'Number in the first=48; Each one produces=4; Fraction that breed=1/2; Which generation=4', {'Number in it': '384'}, {}),
 ('Generations, x Number', 'Number in the first=47; Each one produces=2; Fraction that breed=1/2; Which generation=5', {'Number in it': '47'}, {}),
 ('Generations, x Number', 'Number in the first=20; Each one produces=6; Fraction that breed=1/2; Which generation=3', {'Number in it': '180'}, {}),
 ('How Many Times', 'The greater one=651.0; The other one=2.42', {'Times greater (ratio)': '269 : 1'}, {}),
 ('How Many Times', 'The greater one=445.0; The other one=20.5', {'Times greater (ratio)': '21.7 : 1'}, {}),
 ('How Many Times', 'The greater one=630.0; The other one=9.16', {'Times greater (ratio)': '68.8 : 1'}, {}),
 ('How Many Times', 'The greater one=483.0; The other one=39.4', {'Times greater (ratio)': '12.3 : 1'}, {}),
 ('How Many Times', 'The greater one=704.0; The other one=17.9', {'Times greater (ratio)': '39.3 : 1'}, {}),
 ('Share in a Ratio', 'Total=113.0; Part 1=4; Part 2=4; Part 3=1; Part 4=6', {'Share 1': '30.1', 'Share 2': '30.1', 'Share 3': '7.53', 'Share 4': '45.2'}, {}),
 ('Share in a Ratio', 'Total=366.0; Part 1=8; Part 2=3; Part 3=8; Part 4=3', {'Share 1': '133', 'Share 2': '49.9', 'Share 3': '133', 'Share 4': '49.9'}, {}),
 ('Share in a Ratio', 'Total=787.0; Part 1=3; Part 2=3; Part 3=5; Part 4=4', {'Share 1': '157', 'Share 2': '157', 'Share 3': '262', 'Share 4': '210'}, {}),
 ('Share in a Ratio', 'Total=745.0; Part 1=4; Part 2=4; Part 3=3; Part 4=9', {'Share 1': '149', 'Share 2': '149', 'Share 3': '112', 'Share 4': '335'}, {}),
 ('Share in a Ratio', 'Total=217.0; Part 1=7; Part 2=8; Part 3=2; Part 4=7', {'Share 1': '63.3', 'Share 2': '72.3', 'Share 3': '18.1', 'Share 4': '63.3'}, {}),
 ('% of a % of a %', 'Starting=1380.0; First %=14.0; then this % of it=49.0; Of that=that %; then divide=6', {'Answer': '15.8'}, {}),
 ('% of a % of a %', 'Starting=2910.0; First %=65.0; then this % of it=27.0; Of that=the rest; then divide=9', {'Answer': '153'}, {}),
 ('% of a % of a %', 'Starting=3350.0; First %=20.0; then this % of it=66.0; Of that=that %; then divide=3', {'Answer': '147'}, {}),
 ('% of a % of a %', 'Starting=2010.0; First %=46.0; then this % of it=61.0; Of that=the rest; then divide=3', {'Answer': '120'}, {}),
 ('% of a % of a %', 'Starting=3240.0; First %=83.0; then this % of it=22.0; Of that=that %; then divide=2', {'Answer': '296'}, {}),
 ('Correlation, r', 'Probability=0.05', {'r': '-0.5409', 'Degrees of freedom': '4', 'Critical value': '0.8114', 'Result': 'not significant'}, dict(table=[['4.39', '86.8'], ['21.2', '101.1'], ['13.2', '103.0'], ['3.28', '118.8'], ['14.8', '88.9'], ['27.0', '78.1']])),
 ("Spearman's Rank", '', {'rs': '-0.6000'}, dict(table=[['4.39', '86.8'], ['21.2', '101.1'], ['13.2', '103.0'], ['3.28', '118.8'], ['14.8', '88.9'], ['27.0', '78.1']])),
 ('Correlation, r', 'Probability=0.01', {'r': '0.9395', 'Degrees of freedom': '6', 'Critical value': '0.8343', 'Result': 'significant'}, dict(table=[['48.2', '230.6'], ['2.04', '141.7'], ['32.2', '175.5'], ['24.6', '193.3'], ['36.8', '220.3'], ['16.6', '175.0'], ['50.0', '227.5'], ['4.69', '122.1']])),
 ("Spearman's Rank", '', {'rs': '0.9286'}, dict(table=[['48.2', '230.6'], ['2.04', '141.7'], ['32.2', '175.5'], ['24.6', '193.3'], ['36.8', '220.3'], ['16.6', '175.0'], ['50.0', '227.5'], ['4.69', '122.1']])),
 ('Correlation, r', 'Probability=0.001', {'r': '-0.9229', 'Degrees of freedom': '8', 'Critical value': '0.8721', 'Result': 'significant'}, dict(table=[['1.61', '137.1'], ['4.54', '112.0'], ['5.44', '97.7'], ['6.66', '105.5'], ['13.6', '120.2'], ['21.4', '77.0'], ['17.2', '70.9'], ['46.8', '18.5'], ['35.0', '60.7'], ['23.4', '74.3']])),
 ("Spearman's Rank", '', {'rs': '-0.8788'}, dict(table=[['1.61', '137.1'], ['4.54', '112.0'], ['5.44', '97.7'], ['6.66', '105.5'], ['13.6', '120.2'], ['21.4', '77.0'], ['17.2', '70.9'], ['46.8', '18.5'], ['35.0', '60.7'], ['23.4', '74.3']])),
 ('Correlation, r', 'Probability=0.05', {'r': '0.8696', 'Degrees of freedom': '10', 'Critical value': '0.5760', 'Result': 'significant'}, dict(table=[['37.9', '200.8'], ['17.8', '138.2'], ['46.6', '213.0'], ['25.4', '183.5'], ['12.8', '164.9'], ['20.8', '158.6'], ['13.3', '172.1'], ['32.1', '177.2'], ['40.4', '211.1'], ['38.0', '185.2'], ['10.8', '128.3'], ['11.5', '153.7']])),
 ("Spearman's Rank", '', {'rs': '0.9091'}, dict(table=[['37.9', '200.8'], ['17.8', '138.2'], ['46.6', '213.0'], ['25.4', '183.5'], ['12.8', '164.9'], ['20.8', '158.6'], ['13.3', '172.1'], ['32.1', '177.2'], ['40.4', '211.1'], ['38.0', '185.2'], ['10.8', '128.3'], ['11.5', '153.7']])),
 ('Correlation, r', 'Probability=0.01', {'r': '-0.8195', 'Degrees of freedom': '13', 'Critical value': '0.6411', 'Result': 'significant'}, dict(table=[['14.8', '117.9'], ['18.4', '65.2'], ['32.8', '39.8'], ['28.6', '78.1'], ['32.4', '35.9'], ['20.9', '94.9'], ['10.3', '93.0'], ['38.7', '17.8'], ['14.1', '69.6'], ['39.2', '23.4'], ['40.0', '32.6'], ['49.2', '19.4'], ['6.65', '82.6'], ['6.34', '90.1'], ['27.2', '94.4']])),
 ("Spearman's Rank", '', {'rs': '-0.7429'}, dict(table=[['14.8', '117.9'], ['18.4', '65.2'], ['32.8', '39.8'], ['28.6', '78.1'], ['32.4', '35.9'], ['20.9', '94.9'], ['10.3', '93.0'], ['38.7', '17.8'], ['14.1', '69.6'], ['39.2', '23.4'], ['40.0', '32.6'], ['49.2', '19.4'], ['6.65', '82.6'], ['6.34', '90.1'], ['27.2', '94.4']])),
 ('Mean and SD', '', {'Mean': '69.40', 'Standard deviation': '19.7', 'Standard error': '11.4', 'Median': '71.40', 'Range': '39.20'}, dict(table=[['88.0'], ['48.8'], ['71.4']])),
 ('Mean and SD', '', {'Mean': '45.814', 'Standard deviation': '32.2', 'Standard error': '14.4', 'Median': '32.000', 'Range': '73.630'}, dict(table=[['29.5'], ['82.0'], ['77.2'], ['32.0'], ['8.37']])),
 ('Mean and SD', '', {'Mean': '44.929', 'Standard deviation': '27.7', 'Standard error': '9.78', 'Median': '47.200', 'Range': '69.470'}, dict(table=[['40.2'], ['50.0'], ['69.4'], ['44.4'], ['3.53'], ['73.0'], ['6.7'], ['72.2']])),
 ('Mean and SD', '', {'Mean': '47.87', 'Standard deviation': '26.2', 'Standard error': '7.88', 'Median': '47.00', 'Range': '71.70'}, dict(table=[['16.4'], ['30.8'], ['71.1'], ['13.5'], ['14.2'], ['47.0'], ['65.4'], ['75.8'], ['62.4'], ['85.2'], ['44.8']])),
 ('Mean and SD', '', {'Mean': '48.544', 'Standard deviation': '24.8', 'Standard error': '6.40', 'Median': '47.900', 'Range': '76.840'}, dict(table=[['85.5'], ['8.66'], ['20.7'], ['47.9'], ['26.8'], ['65.9'], ['57.9'], ['47.5'], ['76.1'], ['50.8'], ['28.7'], ['34.9'], ['76.2'], ['81.1'], ['19.5']])),
 ('Total of Many', 'Number of them=891; Number from each=20; Mass of one=8.72 g; % that count=61.0; Each changes=33; Total mass=? g', {'Total mass': '1.26x105 g'}, {}),
 ('Total of Many', 'Number of them=529; Number from each=27; Mass of one=3.76 g; % that count=29.0; Each changes=-40; Total mass=? g', {'Total mass': '9340 g'}, {}),
 ('Total of Many', 'Number of them=639; Number from each=50; Mass of one=0.347 g; % that count=97.0; Each changes=26; Total mass=? g', {'Total mass': '13600 g'}, {}),
 ('Total of Many', 'Number of them=430; Number from each=71; Mass of one=7.23 g; % that count=64.0; Each changes=22; Total mass=? g', {'Total mass': '1.72x105 g'}, {}),
 ('Total of Many', 'Number of them=115; Number from each=90; Mass of one=1.58 g; % that count=94.0; Each changes=18; Total mass=? g', {'Total mass': '18100 g'}, {}),
 ('Total=RatexAreaxTime', 'Amount in=mg; and per=min; Rate=4.02; Mass or=86.2; Time=18.5 h', {'Total': '3.85x105 mg'}, {}),
 ('Total=RatexAreaxTime', 'Amount in=mg; and per=s; Rate=2.79; Mass or=43.6; Time=3.41 h', {'Total': '1.49x106 mg'}, {}),
 ('Total=RatexAreaxTime', 'Amount in=mg; and per=h; Rate=4.19; Mass or=73.8; Time=18.1 h', {'Total': '5600 mg'}, {}),
 ('Total=RatexAreaxTime', 'Amount in=mg; and per=day; Rate=4.55; Mass or=29.9; Time=4.64 h', {'Total': '26.3 mg'}, {}),
 ('Total=RatexAreaxTime', 'Amount in=mg; and per=week; Rate=5.75; Mass or=83.4; Time=3.46 h', {'Total': '9.88 mg'}, {}),
 ('t-Test, Paired', 'Probability=0.05', {'t': '2.152', 'Degrees of freedom': '4', 'Critical value': '2.776', 'Result': 'not significant'}, dict(table=[['13.7', '15.9'], ['25.3', '26.8'], ['17.5', '19.5'], ['15.9', '19.3'], ['25.9', '24.8']])),
 ('t-Test, Unpaired', 'Probability=0.05', {'t': '0.5010', 'Degrees of freedom': '8', 'Critical value': '2.306', 'Result': 'not significant'}, dict(table=[['13.7', '15.9'], ['25.3', '26.8'], ['17.5', '19.5'], ['15.9', '19.3'], ['25.9', '24.8']])),
 ('t-Test, Paired', 'Probability=0.01', {'t': '3.100', 'Degrees of freedom': '6', 'Critical value': '3.707', 'Result': 'not significant'}, dict(table=[['16.1', '15.9'], ['28.9', '34.8'], ['29.2', '35.9'], ['25.9', '33.7'], ['35.5', '36.3'], ['28.4', '29.2'], ['35.7', '43.8']])),
 ('t-Test, Unpaired', 'Probability=0.01', {'t': '1.040', 'Degrees of freedom': '12', 'Critical value': '3.055', 'Result': 'not significant'}, dict(table=[['16.1', '15.9'], ['28.9', '34.8'], ['29.2', '35.9'], ['25.9', '33.7'], ['35.5', '36.3'], ['28.4', '29.2'], ['35.7', '43.8']])),
 ('t-Test, Paired', 'Probability=0.001', {'t': '2.102', 'Degrees of freedom': '8', 'Critical value': '5.041', 'Result': 'not significant'}, dict(table=[['16.5', '18.6'], ['40.0', '46.5'], ['36.6', '35.1'], ['14.0', '15.8'], ['17.2', '22.4'], ['31.8', '29.0'], ['17.8', '17.2'], ['12.9', '18.1'], ['35.0', '42.9']])),
 ('t-Test, Unpaired', 'Probability=0.001', {'t': '0.4954', 'Degrees of freedom': '16', 'Critical value': '4.015', 'Result': 'not significant'}, dict(table=[['16.5', '18.6'], ['40.0', '46.5'], ['36.6', '35.1'], ['14.0', '15.8'], ['17.2', '22.4'], ['31.8', '29.0'], ['17.8', '17.2'], ['12.9', '18.1'], ['35.0', '42.9']])),
 ('t-Test, Paired', 'Probability=0.05', {'t': '2.496', 'Degrees of freedom': '11', 'Critical value': '2.201', 'Result': 'significant'}, dict(table=[['39.1', '42.9'], ['13.5', '12.3'], ['25.2', '24.4'], ['32.7', '32.1'], ['25.1', '32.2'], ['30.6', '39.5'], ['15.7', '23.8'], ['12.1', '10.2'], ['13.2', '10.9'], ['11.1', '19.5'], ['26.6', '29.1'], ['25.4', '31.6']])),
 ('t-Test, Unpaired', 'Probability=0.05', {'t': '0.7737', 'Degrees of freedom': '22', 'Critical value': '2.074', 'Result': 'not significant'}, dict(table=[['39.1', '42.9'], ['13.5', '12.3'], ['25.2', '24.4'], ['32.7', '32.1'], ['25.1', '32.2'], ['30.6', '39.5'], ['15.7', '23.8'], ['12.1', '10.2'], ['13.2', '10.9'], ['11.1', '19.5'], ['26.6', '29.1'], ['25.4', '31.6']])),
 ('t-Test, Paired', 'Probability=0.01', {'t': '5.975', 'Degrees of freedom': '14', 'Critical value': '2.977', 'Result': 'significant'}, dict(table=[['19.8', '17.0'], ['24.0', '31.7'], ['25.5', '32.1'], ['22.9', '28.4'], ['28.0', '35.3'], ['10.4', '15.0'], ['31.0', '32.9'], ['35.3', '39.5'], ['15.4', '18.5'], ['23.6', '32.4'], ['32.2', '38.9'], ['22.2', '22.3'], ['15.9', '23.8'], ['15.0', '20.9'], ['25.4', '31.7']])),
 ('t-Test, Unpaired', 'Probability=0.01', {'t': '1.809', 'Degrees of freedom': '28', 'Critical value': '2.763', 'Result': 'not significant'}, dict(table=[['19.8', '17.0'], ['24.0', '31.7'], ['25.5', '32.1'], ['22.9', '28.4'], ['28.0', '35.3'], ['10.4', '15.0'], ['31.0', '32.9'], ['35.3', '39.5'], ['15.4', '18.5'], ['23.6', '32.4'], ['32.2', '38.9'], ['22.2', '22.3'], ['15.9', '23.8'], ['15.0', '20.9'], ['25.4', '31.7']])),
 ('Blood Group Cross', 'Parent 1=I(A)I(O); Parent 2=I(B)I(O)', {'Group AB': '1/4=0.25', 'Group A': '1/4=0.25', 'Group B': '1/4=0.25', 'Group O': '1/4=0.25'}, {}),
 ('Blood Group Cross', 'Parent 1=I(A)I(B); Parent 2=I(O)I(O)', {'Group A': '1/2=0.5', 'Group B': '1/2=0.5'}, {}),
 ('Blood Group Cross', 'Parent 1=I(A)I(B); Parent 2=I(A)I(O)', {'Group A': '1/2=0.5', 'Group AB': '1/4=0.25', 'Group B': '1/4=0.25'}, {}),
 ('Blood Group Cross', 'Parent 1=I(B)I(O); Parent 2=I(B)I(O)', {'Group B': '3/4=0.75', 'Group O': '1/4=0.25'}, {}),
 ('Blood Group Cross', 'Parent 1=I(A)I(B); Parent 2=I(A)I(B)', {'Group A': '1/4=0.25', 'Group AB': '1/2=0.5', 'Group B': '1/4=0.25'}, {}),
 ('Chi2: Table', 'Probability=0.05', {'Chi-squared': '10.28', 'Degrees of freedom': '1', 'Critical value': '3.841', 'Result': 'significant'}, dict(table=[['60', '33', '', ''], ['16', '29', '', '']])),
 ('Chi2: Table', 'Probability=0.01', {'Chi-squared': '10.92', 'Degrees of freedom': '2', 'Critical value': '9.210', 'Result': 'significant'}, dict(table=[['42', '52', '31', ''], ['57', '35', '56', '']])),
 ('Chi2: Table', 'Probability=0.001', {'Chi-squared': '24.06', 'Degrees of freedom': '4', 'Critical value': '18.47', 'Result': 'significant'}, dict(table=[['19', '33', '21', ''], ['54', '19', '12', ''], ['59', '29', '27', '']])),
 ('Chi2: Table', 'Probability=0.05', {'Chi-squared': '14.54', 'Degrees of freedom': '3', 'Critical value': '7.815', 'Result': 'significant'}, dict(table=[['38', '14', '8', '30'], ['48', '47', '11', '22']])),
 ('Chi2: Table', 'Probability=0.01', {'Chi-squared': '51.02', 'Degrees of freedom': '6', 'Critical value': '16.81', 'Result': 'significant'}, dict(table=[['25', '50', '27', ''], ['29', '21', '50', ''], ['33', '44', '19', ''], ['42', '12', '32', '']])),
 ('Meiosis: Combinations', 'Diploid=4', {'Homologous pairs, n': '2', 'Different gametes': '4', 'After fertilisation': '16'}, {}),
 ('Meiosis: Combinations', 'Diploid=8', {'Homologous pairs, n': '4', 'Different gametes': '16', 'After fertilisation': '256'}, {}),
 ('Meiosis: Combinations', 'Diploid=14', {'Homologous pairs, n': '7', 'Different gametes': '128', 'After fertilisation': '16384'}, {}),
 ('Meiosis: Combinations', 'Diploid=20', {'Homologous pairs, n': '10', 'Different gametes': '1024', 'After fertilisation': '1048576'}, {}),
 ('Meiosis: Combinations', 'Diploid=38', {'Homologous pairs, n': '19', 'Different gametes': '524288', 'After fertilisation': '2.75x1011'}, {}),
 ('Potometer, Bubble', 'Diameter=1.46; Distance=47.0; Time=9.25 min; Rate per=h', {'Volume': '78.7 mm3', 'Rate': '510 mm3 h-1'}, {}),
 ('Potometer, Bubble', 'Diameter=1.38; Distance=31.6; Time=16.4 min; Rate per=h', {'Volume': '47.3 mm3', 'Rate': '173 mm3 h-1'}, {}),
 ('Potometer, Bubble', 'Diameter=1.6; Distance=27.9; Time=28.0 min; Rate per=h', {'Volume': '56 mm3', 'Rate': '120 mm3 h-1'}, {}),
 ('Potometer, Bubble', 'Diameter=2.09; Distance=68.6; Time=1.78 min; Rate per=h', {'Volume': '235 mm3', 'Rate': '7930 mm3 h-1'}, {}),
 ('Potometer, Bubble', 'Diameter=2.39; Distance=54.8; Time=19.4 min; Rate per=h', {'Volume': '246 mm3', 'Rate': '760 mm3 h-1'}, {}),
 ('Probability: Multiply', 'Probability=0.42; and of another=0.67; Number=154', {'Probability': '0.281', 'as a percentage': '28.1 %', 'Number expected': '43.34'}, {}),
 ('Probability: Multiply', 'Probability=0.28; and of another=0.73; Number=146', {'Probability': '0.204', 'as a percentage': '20.4 %', 'Number expected': '29.84'}, {}),
 ('Probability: Multiply', 'Probability=0.25; and of another=0.75; Number=320', {'Probability': '0.188', 'as a percentage': '18.8 %', 'Number expected': '60.00'}, {}),
 ('Probability: Multiply', 'Probability=0.5; and of another=0.0625; Number=320', {'Probability': '0.0313', 'as a percentage': '3.13 %', 'Number expected': '10.00'}, {}),
 ('Probability: Multiply', 'Probability=0.1; and of another=0.35; Number=320', {'Probability': '0.0350', 'as a percentage': '3.50 %', 'Number expected': '11.20'}, {}),
 ('Rate=1/Time', 'Time=45.9; Divide=1', {'Rate': '0.0218 s-1'}, {}),
 ('Rate=1/Time', 'Time=288.0; Divide=1000', {'Rate': '3.472 s-1'}, {}),
 ('Rate=1/Time', 'Time=75.8; Divide=1', {'Rate': '0.0132 s-1'}, {}),
 ('Rate=1/Time', 'Time=213.0; Divide=100', {'Rate': '0.4695 s-1'}, {}),
 ('Rate=1/Time', 'Time=18.0; Divide=10', {'Rate': '0.556 s-1'}, {}),
 # --- Biological Molecules
 ('Dilution, Stock', 'Conc. of stock=1; Conc. wanted=0.04; Total=20', {'Volume of stock': '0.80 cm3', 'Volume of water': '19.2 cm3', 'Dilution factor': '25'},
  dict(paper='Jun19 P1 08.1', marks=2, unit='Conc. of stock=1000 mmol dm-3; Conc. wanted=40 mmol dm-3; Total=20', zero='Total', miss='Total=20', bad='Conc. of stock=1; Conc. wanted=2; Total=20')),
 ('Dilution, Stock', 'Concentrations=g dm; Conc. of stock=1000 ppm; Conc. wanted=10 ppm; Total=40', {'Volume of stock': '0.40 cm3', 'Volume of water': '39.6 cm3'}, dict(paper='Jun19 P2 03.5', marks=1)),
 ('Dilution, Stock', 'Conc. of stock=2.0; Volume of stock=5.0; Total=50', {'Conc. wanted': '0.20 mol dm-3', 'Volume of water': '45 cm3'}, {}),       # 2*5/50
 ('Serial Dilution', 'Conc. at=1.0; Dilution each=10; Number of=3; Volume in=10', {'Conc. after them all': '0.0010 mol dm-3', 'Volume moved on': '1 cm3', 'Water in each tube': '9 cm3'},
  dict(work=['After 2: 0.01 mol'], zero='Conc. at', miss='Conc. at=1.0', bad='Conc. at=1.0; Dilution each=0.5; Number of=3')),
 *[('Serial Dilution', 'Concentrations=%s; Conc. at=8.0; Dilution each=2; Conc. after=0.50' % o, {'Number of dilutions': '4'}, dict(work=['After 4: 0.5' + u])) for o, u in     # 8, 4, 2, 1, .5
   (('mol', ' mol dm-3'), ('g dm', ' g dm-3'), ('%', ' %'), ('cells', ' per cm3'), ('units', ''))],
 ('Rate', 'Amount in=cm; or the change=6.2e-4; Time=48 h; Rate per=h; Also=g; Mass or=40', {'Rate for each': '3.2x10-7 cm3 g-1 h-1'}, dict(paper='Jun22 P2 04.5', marks=1)),
 ('Rate', 'Amount in=(units); or the change=-24.5; Time=90 years; Rate per=10 years', {'Rate': '-2.72 per 10 years'}, dict(paper='Jun20 P1 09.3', marks=2)),
 ('Rate', 'Amount at start=2.0; Amount at end=8.0; Time=3.0', {'or the change': '6.0 cm3', 'Rate': '2.0 cm3 min-1'},
  dict(unit='Amount at start=2.0; Amount at end=8.0; Time=180 s', zero='Time', miss='Amount at start=2.0; Time=3.0', bad='Amount at start=2.0; Amount at end=8.0; Time=-3')),
 *[('Rate', 'or the change=12; Time=2.0 h; Rate per=%s' % o, {'Rate': v}, {}) for o, v in     # 12 in 7200 s; 6 an hour
   (('min', '0.10 cm3 min-1'), ('s', '0.0017 cm3 s-1'), ('h', '6.0 cm3 h-1'), ('day', '140 cm3 day-1'), ('year', '53000 cm3 year-1'))],
 *[('Rate', 'Amount in=%s; or the change=12; Time=2.0 h; Rate per=h; Also=%s; Mass or=3.0' % (a, x), {'Rate for each': v}, {}) for a, x, v in     # 6/3
   (('mm3', 'kg', '2.0 mm3 kg-1 h-1'), ('g', 'cm', '2.0 g cm-2 h-1'), ('mg', 'm', '2.0 mg m-2 h-1'), ('mm', 'g', '2.0 mm g-1 h-1'), ('\xb5mol', 'm', '2.0 \xb5mol m-2 h-1'), ('%', 'kg', '2.0 % kg-1 h-1'))],
 ('Rate=1/Time', 'Time=45', {'Rate': '0.0222 s-1'}, dict(unit='Time=0.750 min', zero='Time', miss='', bad='Time=-45')),       # .02222
 ('Rate=1/Time', 'Time=45; Divide=1000', {'Rate': '22.2 s-1'}, {}),
 ('Temperature, Q10', 'Rate at the lower=2.0; Lower=20; Rate at the higher=5.0; Higher=30', {'Q10': '2.5'},
  dict(zero='Rate at the lower', miss='Rate at the lower=2.0; Lower=20', bad='Rate at the lower=2.0; Lower=30; Rate at the higher=5.0; Higher=20')),
 ('Temperature, Q10', 'Rate at the lower=2.0; Lower=20; Rate at the higher=8.0; Higher=40', {'Q10': '2.0'}, {}),            # 4^(10/20)
 ('Temperature, Q10', 'Rate at the lower=2.0; Lower=20; Higher=40; Q10=3.0', {'Rate at the higher T': '18'}, {}),           # 2*3^2
 ('pH of a Solution', 'pH=2.0; pH of another=5.0', {'Times more H+ in it': '0.0010'}, dict(miss='', bad='[H+]=-1', zero='[H+]=0')),
 ('pH of a Solution', '[H+]=0.0050', {'pH': '2.30'}, dict(unit='[H+]=5.0 mmol dm-3')),           # -log .005 = 2.301
 ('Rf Value', 'Distance of the spot=4.2 cm; Distance of solvent=7.0 cm', {'Rf': '0.60'}, dict(unit='Distance of the spot=42 mm; Distance of solvent=7.0 cm', miss='Distance of the spot=4.2', bad='Distance of the spot=9 cm; Distance of solvent=7 cm', zero='Distance of solvent')),
 ('DNA: % of Bases', 'Adenine=22', {'Thymine (T)': '22 %', 'Cytosine (C)': '28 %', 'Guanine (G)': '28 %'}, dict(miss='', bad='Adenine=60', zero='Adenine=101')),     # (100-44)/2
 ('DNA: % of Bases', 'Percentages=one; Strand 1: A=16; Strand 1: T=34; Strand 1: C=29', {'Strand 1: G': '21 %', 'Strand 2: T': '16 %', 'Strand 2: A': '34 %', 'Strand 2: G': '29 %', 'Strand 2: C': '21 %'}, {}),
 ('DNA to Amino Acids', 'DNA, base=9.531 kilobases', {'Length of the DNA': '3.241 \xb5m'}, dict(paper='Jun19 P2 05.2', marks=2)),
 ('DNA to Amino Acids', 'DNA, base=1200; Bases in introns=300; Stop=yes', {'Bases in mRNA': '900 bases', 'Amino acids': '299', 'Length of the DNA': '0.408 \xb5m'},     # 900/3-1; 120*3.4
  dict(unit='DNA, base=1.200 kilobases; Bases in introns=0.300 kilobases; Stop=yes', zero='DNA, base', miss='', bad='DNA, base=1201')),
 ('DNA to Amino Acids', 'Length of the=0.340', {'DNA, base pairs': '1000 bases', 'Amino acids': '333'}, {}),
 # --- Cells
 ('Magnification', 'Size of image=4.5; Magnification=500; Uncertainty, ruler=1', {'Actual size': '9.0 \xb5m', 'Uncertainty, size \xb1': '2.0 \xb5m'},
  dict(paper='Jun19 P1 01.3', marks=2, unit='Size of image=0.45 cm; Magnification=500; Uncertainty, ruler=1', zero='Magnification', miss='Size of image=4.5', bad='Size of image=-4.5; Magnification=500')),
 ('Magnification', 'Size of image=50; Actual size=2.5', {'Magnification': '20000'}, {}),
 ('Magnification', 'Size of image=4.5; Actual size=30 mm', {}, dict(work=['Check the value: Magnification=0.15'])),
 ('Water Potential', 'Solute=-1.1 MPa; Pressure=0.4 MPa; psi of the=-0.7 MPa', {'Water moves': 'no net movement'}, {}),
 ('Water Potential', 'Solute=-0.9 MPa; Pressure=0.6 MPa; psi of the=-0.3 MPa', {'Water moves': 'no net movement'}, {}),
 ('Water Potential', 'Solute=-1200; Pressure=500; psi of the=-0.7 MPa', {'Water moves': 'no net movement'}, {}),
 ('Do SD Bars Overlap?', 'The question=2 SD; Mean of A=3.3; SD, 2 SD or SE of A=0.6; Mean of B=4.2; SD, 2 SD or SE of B=0.3', {'The bars': 'overlap'}, dict(work=['just touch'])),
 ('Do SD Bars Overlap?', 'The question=2 SD; Mean of A=12; SD, 2 SD or SE of A=1.5; Mean of B=15; SD, 2 SD or SE of B=1.5', {'The bars': 'overlap'}, dict(work=['just touch'])),
 ('Water Potential', 'Solute=-0.42; Pressure=0.20', {}, dict(work=['Check the unit: Solute', 'Is it in MPa?'])),
 ('Scale Bar', 'Scale bar, m=20; Scale bar, its=10; Size of image=50', {'Magnification': '2000', 'Actual size': '25 \xb5m'}, dict(unit='Scale bar, m=2.0 cm; Scale bar, its=0.010 mm; Size of image=50', zero='Scale bar, its', miss='Scale bar, m=20', bad='Scale bar, m=-20; Scale bar, its=10')),
 ('Eyepiece Graticule', 'Stage divisions=10; Same=40; Object=24', {'One eyepiece division': '2.5 \xb5m', 'Actual size': '60 \xb5m'}, dict(unit='One stage=10 \xb5m; Stage divisions=10; Same=40; Object=24', zero='Same', miss='Object=24', bad='Stage divisions=-10; Same=40')),
 ('Mitotic Index', 'Cells in mitosis=12; Total=80; Length=24', {'Mitotic index': '0.15', 'Time in the stage': '3.6 h'}, dict(unit='Cells in mitosis=12; Total=80; Length=1440 min', zero='Total', miss='Total=80', bad='Cells in mitosis=90; Total=80')),
 ('Counting Cells', 'Cells or=45; Volume counted=0.10; Dilution=10000; Whole=250', {'Cells in the original': '4.5x106 per cm3', 'Cells in all of it': '1.1x109'}, dict(unit='Cells or=45; Volume counted=0.00010 dm3; Dilution=10000; Whole=0.250 dm3', zero='Volume counted', miss='Cells or=45', bad='Cells or=-45; Volume counted=0.1')),
 ('Water Potential', 'Solute=-800; Pressure=300; psi of the=-700', {'Water potential psi': '-500 kPa', 'Water moves': 'to the other side'}, dict(work=['higher (less negative)'], miss='Solute=-800', bad='Solute=800; Pressure=300', unit='Solute=-0.800 MPa; Pressure=0.300 MPa; psi of the=-0.700 MPa')),
 ('Water Potential', 'Water potential=-500; Pressure=300; psi of the=-400', {'Solute potential psis': '-800 kPa', 'Water moves': 'in from the other side'}, {}),
 ('Water Potential', 'Water potential=-500; psi of the=-500', {'Water moves': 'no net movement'}, {}),
 *[('Osmosis: Mass Change', 'Concentrations=%s' % o, {'% change at 0.2': '10 %', '% change at 0.6': '-2 %', 'No change at': '0.53' + u}, dict(table=[['0.2', '5.00', '5.50'], ['0.4', '5.00', '5.20'], ['0.6', '5.00', '4.90']], zero=[['0.2', '0', '5']], miss=[['0.2', '5.00', '']], bad=[['0.2', '-5', '5']])) for o, u in     # .4+.2*4/6
   (('mol', ' mol dm-3'), ('g dm', ' g dm-3'), ('%', ' %'), ('cells', ' per cm3'), ('units', ''))],
 *[('Convert a Unit', 'Quantity=%s; %s' % (q, a), {'in this unit': v}, m) for q, a, v, m in (
   ('Length', 'Length=0.25', '250 \xb5m', dict(miss='Quantity=Length', bad='Length=-1')),
   ('Area', 'Area=250', '2.5 cm2', {}), ('Volume', 'Volume=35 dm3', '35000 cm3', {}), ('Mass', 'Mass=0.035', '35 mg', {}), ('Time', 'Time=0.136', '136 ms', {}),
   ('Energy', 'Energy=2.5', '2500 J', {}), ('Energy per area', 'Energy per=2.5', '25000 kJ ha-1', {}), ('Concentration', 'Concentration=0.010', '10 mg dm-3', {}))],
 # --- Exchange and Transport
 ('Surface Area: Volume', 'Shape=Cube; Lengths in=mm; Length of=3.0', {'Surface area': '54 mm2', 'Volume': '27 mm3', 'Surface area:volume': '2.0 : 1'}, dict(zero='Length of', miss='Shape=Cube', bad='Length of=-3')),
 ('Surface Area: Volume', 'Shape=Cuboid; Lengths in=cm; Length of=2.0; Width=3.0; Height=4.0', {'Surface area': '52 cm2', 'Volume': '24 cm3', 'Surface area:volume': '2.2 : 1'}, {}),      # 2(6+8+12)
 ('Surface Area: Volume', 'Shape=Sphere; Lengths in=mm; Diameter=35.8; pi=3.14', {'Volume': '24000 mm3'}, dict(paper='Jun19 P3 06.5 (first step)', marks=1, work=['24011.9'])),
 *[('Surface Area: Volume', 'Shape=Cylinder; Lengths in=%s; Diameter=2.0; Height=10; Ends=%s' % (u, e), {'Surface area': a, 'Volume': v}, {}) for u, e, a, v in     # 20pi+2pi, 20pi+pi, 20pi; 10pi
   (('\xb5m', 'both', '69 \xb5m2', '31 \xb5m3'), ('m', 'one', '66 m2', '31 m3'), ('nm', 'none', '63 nm2', '31 nm3'))],
 ('Surface Area: Volume', 'Shape=Areas; Surface area=7.4e3; Volume=2.3e4', {'Surface area:volume': '0.32 : 1'}, dict(paper='Jun22 P1 08.2 (a)', marks=1)),
 ('Surface Area: Volume', 'Shape=Areas; Surface area=1.1e4; Surface area:=0.13', {'Volume': '85000 \xb5m3'}, dict(paper='Jun22 P1 08.2 (b)', marks=1)),
 ('Circle: Area', 'Diameter=3e3 \xb5m; Area of the whole=1.094e3', {'% of the whole': '0.65 %'}, dict(paper='Jun20 P2 01.3', marks=2, zero='Diameter', miss='', bad='Diameter=-3')),
 ('Circle: Area', 'Diameter=4.0-2.2 nm; pi=3.14; Area=? nm2', {'Area': '2.5 nm2'}, dict(paper='Jun22 P1 03.4', marks=2)),
 ('Circle: Area', 'or radius=5.0', {'Area': '79 mm2', 'Circumference': '31 mm', 'Diameter': '10 mm'}, dict(unit='or radius=0.50 cm')),
 ('Cardiac Output', 'Heart rate=64; Cardiac=4700', {'Stroke volume': '73.4 cm3'}, dict(paper='Jun19 P3 03.5', marks=1, work=['73.4375'])),
 ('Cardiac Output', 'Time of=0.36', {'Heart rate': '167 min-1'}, dict(paper='Jun20 P1 03.4', marks=1)),
 ('Cardiac Output', 'Heart rate=70; Stroke=75', {'Cardiac output': '5250 cm3 min-1'}, dict(work=['5250'], unit='Heart rate=70; Stroke=0.0750 dm3', zero='Stroke', miss='Stroke=75', bad='Heart rate=-70; Stroke=75')),
 ('Pulmonary Ventilation', 'Time of=4; Tidal=0.50', {'Breathing rate': '15 min-1', 'Pulmonary ventilation': '7.5 dm3 min-1'}, dict(unit='Time of=4; Tidal=500 cm3', zero='Tidal', miss='Tidal=0.5', bad='Time of=-4; Tidal=0.5')),
 *[('Potometer, Bubble', 'Diameter=0.80; Distance=35; Time=10; Rate per=%s; Also=%s%s' % (w, x, '; Mass or=2.0' if m else ''), {'Volume': '18 mm3', ('Rate for each' if m else 'Rate'): v}, {}) for w, x, m, v in     # pi*.16*35 = 17.593
   (('min', 'nothing', 0, '1.8 mm3 min-1'), ('s', 'g', 1, '0.015 mm3 g-1 s-1'), ('h', 'kg', 1, '53 mm3 kg-1 h-1'), ('day', 'cm', 1, '1300 mm3 cm-2 day-1'), ('year', 'm', 1, '460000 mm3 m-2 year-1'), ('10 years', 'nothing', 0, '9.2x106 mm3 per 10 years'))],
 ('Potometer, Bubble', 'Diameter=0.80; Distance=35', {'Volume': '18 mm3'}, dict(unit='Diameter=0.080 cm; Distance=3.5 cm', zero='Diameter', miss='Distance=35', bad='Diameter=-1; Distance=35')),
 ('Surface Area: Volume', 'Shape=Cube; Surface area:=0.50', {'Length of a side': '12 \xb5m', 'Volume': '1700 \xb5m3'}, {}),      # 6/.5
 ('Surface Area: Volume', 'Shape=Sphere; Surface area:=0.50', {'or radius': '6.0 \xb5m', 'Volume': '900 \xb5m3'}, {}),      # 3/.5; 288pi
 # --- Variation, Biodiversity
 ('Index of Diversity', 'Formula=d=1', {'Index of diversity': '0.707'}, dict(paper='Jun22 P1 01.4', marks=2, table=[['2'], ['4'], ['5'], ['7'], ['15'], ['36'], ['51']])),
 ('Index of Diversity', 'Formula=d=N', {'Index of diversity': '3.22'}, dict(table=[['10'], ['5'], ['3'], ['2']], work=['118'], zero=[['0'], ['0']], miss=[['5']], bad=[['-5'], ['3']])),     # 20*19/(90+20+6+2)
 ('Meiosis: Combinations', 'Diploid=46', {'Homologous pairs, n': '23', 'Different gametes': '8388608', 'After fertilisation': '7.04x1013'}, dict(zero='Diploid', miss='', bad='Diploid=7')),
 ('Mean and SD', '', {'Mean': '4', 'Standard deviation': '1.63', 'Standard error': '0.816', 'Median': '4', 'Mode': '4', 'Range': '4'}, dict(table=[['2'], ['4'], ['4'], ['6']], miss=[['2']])),       # sqrt(8/3)
 ('Mean and SD', 'Frequencies=in a second', {'Mean': '4', 'Standard deviation': '1.63'}, dict(table=[['2', '1'], ['4', '2'], ['6', '1']], zero=[['2', '0'], ['4', '0']], miss=[['2', '1']], bad=[['2', '1'], ['4', '']])),
 ('Do SD Bars Overlap?', 'The question=1 SD, bars; Mean of A=10; SD, 2 SD or SE of A=1; Mean of B=15; SD, 2 SD or SE of B=1', {'The bars': 'do not overlap', 'A': '8 to 12', 'B': '13 to 17'}, dict(miss='Mean of A=10; SD, 2 SD or SE of A=1; Mean of B=15; SD, 2 SD or SE of B=1', bad='The question=2 SD; Mean of A=10; SD, 2 SD or SE of A=-1; Mean of B=15; SD, 2 SD or SE of B=1')),
 ('Do SD Bars Overlap?', 'The question=2 SD; Mean of A=10; SD, 2 SD or SE of A=3; Mean of B=15; SD, 2 SD or SE of B=2', {'The bars': 'overlap', 'A': '7 to 13'}, {}),
 ('Do SD Bars Overlap?', 'The question=1 SD or SE; Mean of A=10; SD, 2 SD or SE of A=2; Mean of B=15; SD, 2 SD or SE of B=2', {'The bars': 'do not overlap'}, {}),
 # --- Energy Transfers
 *[(f, 'All in=%s; %s' % (u, v), {k: a + w for k, a in want}, m if not i else {}) for f, v, want, m in (
   ('Production: NPP=GPP-R', 'Gross=20000; Respiration=12000', (('Net production, NPP', '8000'), ), dict(miss='Gross=20000', bad='Gross=-2; Respiration=1')),
   ('Consumers: N=I-(F+R)', 'Ingested=2500; Faeces=1500; Respiration=800', (('Net production, N', '200'), ), dict(zero='Ingested', miss='Ingested=2500; Faeces=1500', bad='Ingested=-1; Faeces=1; Respiration=1')))
   for i, (u, w) in enumerate((('kJ m', ' kJ m-2 year-1'), ('kJ ha', ' kJ ha-1 year-1'), ('g m', ' g m-2 year-1'), ('kg', ' kg ha-1 year-1'), ('\xb5mol', ' \xb5mol m-2 s-1'), ('(other)', '')))],
 ('Production: NPP=GPP-R', 'Gross=20000; Respiration=12000', {'NPP as % of GPP': '40 %'}, {}),
 ('Consumers: N=I-(F+R)', 'Ingested=2500; Faeces=1500; Respiration=800', {'Efficiency, N of I': '8 %'}, {}),
 ('Production: NPP=GPP-R', 'Respiration=12000; NPP as=40', {'Gross production, GPP': '20000 kJ m-2 year-1', 'Net production, NPP': '8000 kJ m-2 year-1'}, {}),
 ('Consumers: N=I-(F+R)', 'Faeces=1500; Respiration=800; Efficiency=8.0', {'Ingested food, I': '2500 kJ m-2 year-1'}, {}),
 ('Transfer Efficiency', 'Energy available=8000; Energy transferred=900', {'Efficiency': '11.3 %', 'Energy lost': '7100 kJ'}, dict(unit='Energy available=8.000 MJ; Energy transferred=900', zero='Energy available', miss='Energy available=8000', bad='Energy available=800; Energy transferred=900')),
 ('% of a % of a %', 'First=2.1; then this % of it=12.7*58.2/100', {'Answer': '0.155 %'}, dict(paper='Jun19 P2 01.2', marks=1)),
 ('% of a % of a %', 'Starting=24525; First=12.7; then this % of it=5.7', {'Answer': '178'}, dict(paper='Jun19 P2 01.3', marks=2, work=['177.5'], zero='Starting', miss='Starting=24525', bad='Starting=24525; First=-3')),
 ('% of a % of a %', 'Starting=1292337; First=4.73; then divide=7.18; The answer=a number', {'Answer': '8514'}, dict(paper='Jun20 P3 04.3', marks=2)),
 ('% of a % of a %', 'Starting=525048; First=30.4; then this % of it=5; then divide=12; The answer=a number', {'Answer': '665'}, dict(paper='Jun20 P3 05.1', marks=2)),
 ('% of a % of a %', 'First=45; then this % of it=48; The answer=a meas', {'Answer': '21.6 %'}, dict(paper='Jun22 P2 02.2', marks=1)),
 ('Respiratory Quotient', 'CO2=18; O2=26', {'RQ': '0.692'}, dict(work=['lipid about 0.7'], zero='O2', miss='CO2=18', bad='CO2=-1; O2=2')),
 ('Calorimeter: Energy', 'Volume=100; Temperature rise=15.7; Mass burned=2', {'Energy in 1 g': '3.28 kJ g-1'}, dict(paper='Jun20 P2 03.2', marks=2, unit='Volume=0.100 dm3; Temperature rise=15.7; Mass burned=2000 mg', zero='Mass burned', miss='Volume=100', bad='Volume=100; Temperature at start=30; Temperature at end=20')),
 ('Calorimeter: Energy', 'Volume=50; Temperature at start=20.0; Temperature at end=30.0', {'Heat released': '2.09 kJ'}, {}),          # 50*4.18*10
 ('Total=RatexAreaxTime', 'Rate=8.8; Mass or=12000; Time=95 min', {'Total': '6.0x108 \xb5mol'}, dict(paper='Jun22 P3 05.1', marks=3, work=['6.0192x108'], unit='Rate=8.8; Mass or=12000; Time=5700 s', zero='Time', miss='Rate=8.8', bad='Rate=-1; Mass or=2; Time=3')),
 *[('Total=RatexAreaxTime', 'Amount in=%s; Rate for each=%s; and per=%s; Rate=2.0; Mass or=5.0; Time=6.0 h' % (a, x, w), {'Total': v}, {}) for a, x, w, v in     # 10 x 360 min, 21600 s, 6 h, 1/4 day, 1/1460 year
   (('mmol', 'g', 'min', '3600 mmol'), ('mg', 'kg', 's', '220000 mg'), ('g', 'cm', 'h', '60 g'), ('kJ', 'm', 'day', '2.5 kJ'), ('cm3', 'm', 'year', '0.0068 cm3'), ('(units)', 'm', '10 years', '0.00068'))],
 ('Light, Inverse Square', 'Intensity, first=1.0; Distance, first=10; Distance, second=20', {'Intensity, second': '0.25'}, dict(unit='Intensity, first=1.0; Distance, first=100 mm; Distance, second=0.20 m', zero='Distance, second', miss='Distance, first=10', bad='Intensity, first=-1; Distance, first=1; Distance, second=2')),
 # --- Nerves and Responses
 ('Speed (Impulse)', 'Distance=48; Time=? h; Speed=259 mm min-1', {'Time': '3 h'}, dict(paper='Jun19 P3 05.4', marks=2, acc=7)),
 ('Speed (Impulse)', 'Distance=1.75; Time=136 ms', {'Speed': '12.9 m s-1'}, dict(paper='Jun22 P3 02.4', marks=2, unit='Distance=175 cm; Time=0.136 s', zero='Time', miss='Distance=1.75', bad='Distance=-1; Time=2')),
 ('Refractory Period', 'Refractory=2.0', {'Maximum frequency': '500 impulses s-1'}, dict(unit='Refractory=0.0020 s', zero='Refractory', miss='', bad='Refractory=-2')),
 ('Dose for Body Mass', 'Dose=35; Body mass in=g; Body mass=230.45', {'Mass of drug': '8.07x10-3 g'}, dict(paper='Jun22 P2 08.1', marks=2, acc=8, unit='Dose=35; Body mass in=kg; Body mass=0.23045', zero='Body mass', miss='Dose=35', bad='Dose=-35; Body mass in=g; Body mass=2')),
 # --- Genetics, Populations
 ('Hardy-Weinberg', 'Dominant=64', {'Aa, carriers: 2pq': '48 %', 'Allele a (recessive), q': '0.60'}, dict(paper='Jun19 P2 06.5', marks=2, unit='Dominant=0.64 (0 to 1)', miss='', bad='Dominant=164', zero='Number in population=0')),
 ('Hardy-Weinberg', 'Recessive feature=9.0', {'Aa, carriers: 2pq': '42 %'}, dict(paper='Jun20 P2 06.4', marks=2)),
 ('Hardy-Weinberg', 'Number in population=400; Number with aa=36', {'Allele a (recessive), q': '0.300', 'Number with Aa': '168', 'Number with AA': '196'}, {}),    # q2 = .09; .42*400, .49*400
 ('Hardy-Weinberg', 'Aa, carriers=32', {'One allele': '0.8', 'The other allele': '0.2'}, dict(bad='Aa, carriers=60')),      # 2*.8*.2
 ('Hardy-Weinberg', 'Recessive=0.04', {'Dominant feature': '99.96 %'}, {}),
 ('Hardy-Weinberg', 'Number with aa=1; Number in=2500', {'Dominant feature': '99.96 %'}, {}),
 ('Hardy-Weinberg', 'Number with AA=20; Number with Aa=50; Number with aa=30', {'Allele A, p': '0.45', 'Expected Aa': '49.5'}, dict(bad='Number with AA=20; Number with Aa=50; Number with aa=30; Number in=110')),
 ('Growth Rate Constant', 'Number at the start=100; Number at the end=800; Time between=3', {'Growth rate constant': '0.693 h-1'}, dict(work=['k=(ln N-ln N0)/t'])),
 ('Allele Frequencies', 'Number with AA=20; Number with Aa=50; Number with aa=30', {'Allele A, p': '0.45', 'Allele a, q': '0.55', 'Expected AA': '20.25', 'Expected Aa': '49.5', 'Expected aa': '30.25'}, dict(zero='Number with AA=0; Number with Aa=0; Number with aa=0', miss='Number with AA=20', bad='Number with AA=2.5; Number with Aa=5; Number with aa=3')),
 ('Three Alleles, ABO', 'Allele I(A)=0.15; Allele I(O)=0.65', {'Allele I(B), q': '0.20', 'Group O': '42 %'}, dict(paper='Jun22 P2 06.4', marks=1, miss='Allele I(A)=0.15', bad='Allele I(A)=0.75; Allele I(O)=0.65')),
 ('Three Alleles, ABO', 'Group A=45; Group O=36', {'Allele I(O), r': '0.60', 'Allele I(A), p': '0.30', 'Allele I(B), q': '0.10'}, {}),      # sqrt .81 - .6
 ('Genetic Cross', 'Number that=160', {'Genotypes': '1 AA : 2 Aa : 1 aa', 'Phenotype ratio': '3 : 1', 'Phenotype aa': '1/4, 25 %'}, dict(work=['=120'], bad='Number that=2.5')),
 ('Genetic Cross', 'Second gene=yes; Number that=160', {'Phenotype ratio': '9 : 3 : 3 : 1', 'Phenotype aabb': '1/16, 6.25 %'}, dict(work=['=90'])),
 ('Genetic Cross', 'Alleles=codominant', {'Phenotype ratio': '1 : 2 : 1'}, {}),
 *[('Genetic Cross', 'Parent 1, gene A=%s; Parent 2, gene A=%s; Second gene=yes; Parent 1, gene B=%s; Parent 2, gene B=%s' % (a, b, a.replace('A', 'B').replace('a', 'b'), b.replace('A', 'B').replace('a', 'b')), {'Phenotype ratio': r}, {}) for a, b, r in
   (('AA', 'aa', '1'), ('Aa', 'aa', '1 : 1 : 1 : 1'), ('aa', 'AA', '1'), ('aa', 'Aa', '1 : 1 : 1 : 1'))],
 *[('Sex-Linked Cross', 'Mother=%s; Father=%s; The condition=%s' % (m, f, c), {'Sons with it': s, 'Daughters with it': d, 'Of all children': a}, {}) for m, f, c, s, d, a in
   (('X(A)X(a)', 'X(A)Y', 'recessive', '1/2, 50 %', 'none', '1/4, 25 %'), ('X(a)X(a)', 'X(A)Y', 'recessive', 'all of them', 'none', '1/2, 50 %'), ('X(A)X(a)', 'X(a)Y', 'recessive', '1/2, 50 %', '1/2, 50 %', '1/2, 50 %'),
    ('X(A)X(A)', 'X(a)Y', 'recessive', 'none', 'none', 'none'), ('X(a)X(a)', 'X(A)Y', 'dominant', 'none', 'all of them', '1/2, 50 %'), ('X(A)X(a)', 'X(A)Y', 'dominant', '1/2, 50 %', 'all of them', '3/4, 75 %'))],
 ('Blood Group Cross', 'Parent 1=I(A)I(O); Parent 2=I(A)I(B); Rhesus=yes; Parent 1, Rh=Rr; Parent 2, Rh=rr; The child=a son', {'Group A positive, son': '1/8=0.125'}, dict(paper='Jun22 P2 06.3', marks=2)),
 *[('Blood Group Cross', 'Parent 1=%s; Parent 2=%s; The child=%s' % (a, b, c), w, {}) for a, b, c, w in
   (('I(A)I(A)', 'I(B)I(B)', 'a child', {'Group AB': '1 (certain)'}), ('I(A)I(O)', 'I(B)I(O)', 'a daughter', {'Group O, daughter': '1/8=0.125'}), ('I(O)I(O)', 'I(O)I(O)', 'a child', {'Group O': '1 (certain)'}),
    ('I(B)I(B)', 'I(A)I(A)', 'a child', {'Group AB': '1 (certain)'}), ('I(B)I(O)', 'I(A)I(O)', 'a child', {'Group O': '1/4=0.25'}), ('I(A)I(B)', 'I(O)I(O)', 'a child', {'Group A': '1/2=0.5', 'Group B': '1/2=0.5'}))],
 ('Blood Group Cross', 'Rhesus=yes; Parent 1, Rh=RR; Parent 2, Rh=RR', {'Group O positive': '1/4=0.25'}, {}),
 ('Blood Group Cross', 'Rhesus=yes; Parent 1, Rh=rr; Parent 2, Rh=Rr', {'Group O negative': '1/8=0.125'}, {}),
 ('Probability: Multiply', 'Probability=1/2; and of another=1/4; Number=80', {'Probability': '0.125', 'as a percentage': '12.5 %', 'which is 1 in': '8', 'Number expected': '10'}, dict(miss='Probability=1/2', bad='Probability=2; and of another=1/2')),
 ('Mark and Recapture', 'Marked, first=30; Caught=25; Population=250', {'Marked in the second': '3'}, dict(paper='Jun22 P2 05.4', marks=1)),
 ('Mark and Recapture', 'Marked, first=40; Caught=50; Marked in=8', {'Population size': '250'}, dict(zero='Marked in', miss='Marked, first=40', bad='Marked, first=40; Caught=50; Marked in=45')),
 ('Quadrats, Density', 'Total=32; Quadrats=3; Density wanted=per mm; Side=250 \xb5m', {'Density': '171 per mm2'}, dict(paper='Jun20 P1 09.1', marks=2)),
 ('Quadrats, Density', 'Total=60; Quadrats=20; Side=0.50; Area of the habitat=200', {'Mean in each': '3', 'Density': '12 per m2', 'Number in all of it': '2400'}, dict(unit='Total=60; Quadrats=20; Side=50 cm; Area of the habitat=0.0200 ha', zero='Side', miss='', bad='Total=-3; Side=1')),
 ('Quadrats, Density', 'Mean=12; Density wanted=per cm; Each=a circle; Diameter=0.40 mm', {'Density': '9500 per cm2'}, dict(work=['=9549'])),       # 12/(pi*.02^2)
 ('Quadrats, Density', 'Mean=3.0; Density wanted=per hec; Each=of known; Area of each=0.25 m2', {'Density': '120000 per ha'}, {}),
 ('Population Growth', 'Number at the start=2000; Time for=90; Time=24', {'Number at the end': '1.31x108', 'Number of divisions': '16'}, dict(paper='Jun20 P2 03.5', marks=2, unit='Number at the start=2000; Time for=1.5 h; Time=1 days', zero='Time for', miss='Time for=90', bad='Number at the start=-2; Time for=90; Time=24')),
 ('Population Growth', 'Number at the start=100; Time for=20; Time=2', {'Number at the end': '6400'}, {}),
 ('Growth Rate Constant', 'Number at the start=100; Number at the end=800; Time between=3.00', {'Growth rate constant': '0.693 h-1'}, dict(zero='Time between', miss='Time between=3', bad='Number at the start=-1; Number at the end=8; Time between=3')),
 ('Log Scale', 'log10 of it=9; log10 of that=12', {'First, % of second': '0.1 %'}, dict(paper='Jun19 P3 06.1', marks=1, miss='', bad='Number=-3', zero='Number=0')),
 ('Log Scale', 'Number=3.98e11', {'log10 of it': '11.6'}, dict(paper='Jun19 P3 06.2 (first step)', marks=1)),
 # --- Statistical Tests
 ('Which Test?', 'The data=numbers; Compared=expected', {'Statistical test': 'Chi-squared'}, dict(paper='Jun19 P1 04.3', marks=1, bad='The data=numbers; Compared=expected; Categories=1')),
 ('Which Test?', 'The data=2 measured; The link=a straight', {'Statistical test': 'Correlation coefficient (r)'}, dict(paper='Jun20 P1 09.2', marks=2, work=['relationship between two'])),
 ('Which Test?', 'The data=numbers; Compared=expected; Categories=4', {'Statistical test': 'Chi-squared', 'Degrees of freedom': '3'}, dict(paper='Jun22 P2 06.5', marks=2)),
 ('Which Test?', 'The data=numbers; Compared=another', {'Statistical test': 'Chi-squared'}, dict(work=['no association'])),
 ('Which Test?', 'The data=measurements; The two=different; Values=20', {'Statistical test': "Student's t-test (unpaired)", 'Degrees of freedom': '18'}, {}),
 ('Which Test?', 'The data=measurements; The two=the same', {'Statistical test': "Student's t-test (paired)"}, {}),
 ('Which Test?', 'The data=2 measured; The link=only', {'Statistical test': 'Correlation coefficient (rs)'}, {}),
 ('Chi2: Ratio', 'Second=a ratio', {'Chi-squared': '0.4700', 'Degrees of freedom': '3', 'Critical value': '7.815', 'Result': 'not significant'},       # Mendel's peas
  dict(table=[['315', '9'], ['108', '3'], ['101', '3'], ['32', '1']], work=['312.75', 'more than 0.05 probability that the difference is due to chance'], zero=[['0', '3'], ['0', '1']], miss=[['315', '9'], ['108', '']], bad=[['31.5', '3'], ['10', '1']])),
 ('Chi2: Ratio', 'Second=expected', {'Chi-squared': '12.80', 'Critical value': '3.841', 'Result': 'significant'}, dict(table=[['18', '10'], ['2', '10']], work=['less than 0.05 probability'], bad=[['18', '10'], ['2', '30']])),      # 64/10 twice
 *[('Chi2: Ratio', 'Second=none; Probability=%s' % l, {'Chi-squared': '10', 'Critical value': c, 'Result': r}, dict(table=[['10', ''], ['20', ''], ['30', '']])) for l, c, r in (('0.05', '5.991', 'significant'), ('0.01', '9.210', 'significant'), ('0.001', '13.82', 'not significant'))],
 *[('Chi2: Table', 'Probability=%s' % l, {'Chi-squared': '4', 'Degrees of freedom': '1', 'Critical value': c, 'Result': r}, dict(table=[['20', '30', '', ''], ['30', '20', '', '']], zero=[['0', '0', '', ''], ['3', '4', '', '']], miss=[['20', '30', '', '']], bad=[['2.5', '3', '', ''], ['4', '5', '', '']])) for l, c, r in
   (('0.05', '3.841', 'significant'), ('0.01', '6.635', 'not significant'), ('0.001', '10.83', 'not significant'))],
 *[('t-Test, Unpaired', 'Probability=%s' % l, {'t': '4', 'Degrees of freedom': '8', 'Critical value': c, 'Result': r}, dict(table=[['12', '15'], ['14', '17'], ['13', '18'], ['15', '16'], ['11', '19']], zero=[['0', '0'], ['0', '0']], miss=[['12', '15']], bad=[['3', '4'], ['3', '5']])) for l, c, r in      # 4/sqrt(2.5/5*2)
   (('0.05', '2.306', 'significant'), ('0.01', '3.355', 'significant'), ('0.001', '5.041', 'not significant'))],
 ('t-Test, Unpaired', 'Data=means; Mean 1=20; SD 1=3; Number in 1=9; Mean 2=25; SD 2=4; Number in 2=16', {'t': '3.536', 'Degrees of freedom': '23', 'Critical value': '2.069'}, dict(miss='Data=means; Mean 1=20', bad='Data=means; Mean 1=20; SD 1=0; Number in 1=9; Mean 2=25; SD 2=4; Number in 2=16')),      # 5/sqrt(1+1)
 *[('t-Test, Paired', 'Probability=%s' % l, {'t': '3.873', 'Degrees of freedom': '3', 'Critical value': c, 'Result': r}, dict(table=[['1', '3'], ['2', '5'], ['3', '4'], ['4', '8']], zero=[['0', '0'], ['0', '0']], miss=[['1', '3'], ['2', '']], bad=[['1', '2'], ['3', '4']])) for l, c, r in      # 2.5*2/sqrt(5/3)
   (('0.05', '3.182', 'significant'), ('0.01', '5.841', 'not significant'), ('0.001', '12.92', 'not significant'))],
 *[('Correlation, r', 'Probability=%s' % l, {'r': '0.9987', 'Degrees of freedom': '3', 'Critical value': c, 'Correlation': 'positive', 'Result': r}, dict(table=[['1', '2.1'], ['2', '3.9'], ['3', '6.2'], ['4', '8.0'], ['5', '9.7']], zero=[['0', '1'], ['0', '2'], ['0', '3']], miss=[['1', '2'], ['2', '']], bad=[['1', '2'], ['2', '3']])) for l, c, r in      # 19.3/sqrt(373.48)
   (('0.05', '0.8783', 'significant'), ('0.01', '0.9587', 'significant'), ('0.001', '0.9911', 'significant'))],
 ('Correlation, r', '', {'r': '-1', 'Correlation': 'negative', 'Result': 'significant'}, dict(table=[['1', '6'], ['2', '4'], ['3', '2']])),
 *[("Spearman's Rank", 'Probability=%s' % l, {'rs': '0.8929', 'Critical value': c, 'Result': r}, dict(table=[['1', '2'], ['2', '1'], ['3', '4'], ['4', '3'], ['5', '6'], ['6', '5'], ['7', '7']], zero=[['0', '1'], ['0', '2'], ['0', '3'], ['0', '4'], ['0', '5']], miss=[['1', '2'], ['2', '3']], bad=[['1', '2'], ['2', '']])) for l, c, r in      # 1-36/336
   (('0.05', '0.7857', 'significant'), ('0.01', '0.9286', 'not significant'), ('0.001', '1', 'not significant'))],
 ("Spearman's Rank", '', {'rs': '-0.925', 'Correlation': 'negative'}, dict(table=[['1', '9'], ['2', '7'], ['2', '6'], ['4', '5'], ['5', '3']], work=['ranks 2.5 and 4', 'share the mean rank'])) ,
 *[('Critical Values', 'Test=%s; %s; Your value=%s; Probability=%s' % (t, d, s, l), {'Critical value': c, 'Result': r}, {}) for t, d, s, l, c, r in
   (('Chi', 'Degrees=3', '8.2', '0.05', '7.815', 'significant'), ('t-test', 'Degrees=10', '2.0', '0.01', '3.169', 'not significant'), ('Correlation', 'Number=12', '-0.60', '0.05', '0.5760', 'significant'), ('Spearman', 'Number=10', '0.70', '0.001', '0.9030', 'not significant'))],
 ('Critical Values', 'Degrees=1', {'Critical value': '3.841'}, dict(zero='Degrees', miss='', bad='Test=Spearman; Number=3')),
 ('What P Means', 'this=0.03', {'Result': 'significant', 'Null hypothesis': 'reject'}, dict(paper='Jun19 P1 04.4', marks=3, work=['0.03 probability (3 %) that the difference is due to chance'], miss='', bad='this=3')),
 ('What P Means', 'P is=more; this=0.5', {'Result': 'not significant', 'Null hypothesis': 'accept'}, dict(paper='Jun22 P3 05.2', marks=2, work=['more than 0.5 probability', 'due to chance'])),
 *[('What P Means', 'P is=%s; this=%s; It is=%s; Compare=%s' % (s, p, w, l), {'Result': r}, dict(work=['the %s is due to chance' % w])) for s, p, w, l, r in
   (('less', '0.01', 'correlation', '0.01', 'significant'), ('equal', '0.002', 'association', '0.001', 'not significant'), ('equal', '0.05', 'difference', '0.05', 'significant'))],
 ('What P Means', 'P is=less; this=0.05; Compare=0.05', {'Result': 'significant'}, dict(bad='P is=less; this=0.05; Compare=0.01')),
 # --- Percentages, Graphs
 ('Percentage', 'Whole=60; Percentage=15', {'Part': '9'}, dict(paper='Jun19 P1 08.3', marks=2, zero='Whole', miss='Whole=60', bad='Part=-1; Whole=2')),
 ('Percentage Change', 'Original=0.75; New=0.80', {'Percentage change': '6.7 %'}, dict(paper='Jun22 P1 06.2', marks=2, zero='Original', miss='Original=2', bad='Original=-1; New=2')),
 ('Percentage Change', 'Original=17.3; New=11.6', {'Percentage change': '-32.9 %'}, dict(paper='Jun20 P1 05.2', marks=2, work=['a decrease of 32.9'])),
 ('Percentage Change', 'New=24012; Percentage=-25.0', {'Original value': '32000'}, dict(paper='Jun19 P3 06.5 (second step)', marks=1, work=['32016'])),
 ('Percentage Change', 'Original=141; Percentage=3.546', {'New value': '146'}, dict(paper='Jun22 P3 01.3 (first step)', marks=1)),
 ('Percentage', 'Part=9; Whole=45', {'Percentage': '20 %'}, {}),
 ('Compare % of Totals', 'Total of A=3.45; % of it=55; Total of B=3.35; % of that=54; Totals=millions', {'Difference': '88500', 'More in': 'A'}, dict(paper='Jun22 P2 02.3', marks=2, zero='Total of A', miss='Total of A=3')),
 ('Compare % of Totals', 'Total of A=200; % of it=10; Total of B=400; % of that=10; Totals=ones', {'Difference': '20', 'More in': 'B'}, {}),
 ('Compare % of Totals', 'Total of A=2; % of it=10; Total of B=4; % of that=5; Totals=thousands', {'In A': '200', 'More in': 'neither: the same'}, {}),
 ('How Many Times', 'The greater=63*23^-0.27; The other=63*550000^-0.27', {'Times greater (ratio)': '15.2 : 1'}, dict(paper='Jun19 P1 09.2', marks=2)),
 ('How Many Times', 'The greater=10.8; The other=6.4', {'Times greater (ratio)': '1.69 : 1'}, dict(paper='Jun20 P3 06.2', marks=2, work=['1.6875'], zero='The other', miss='The other=2', bad='The greater=-1; The other=2')),
 ('How Many Times', 'The greater=5; The other=39', {'Times greater (ratio)': '0.128 : 1'}, dict(paper='Jun22 P3 03.4', marks=1)),
 ('How Many Times', 'The greater=4.92-0.5; The other=3.7-0.5', {'Times greater (ratio)': '1.38 : 1'}, dict(paper='Jun20 P2 07.1', marks=1)),
 ('Share in a Ratio', 'Total=100; Part 1=70; Part 2=30; Part 3=1', {'Share 1': '69.3', 'Share 2': '29.7', 'Share 3': '0.99'}, dict(paper='Jun20 P1 04.1', marks=1, zero='Total', miss='Total=100', bad='Total=-1; Part 1=1; Part 2=1')),
 ('Gradient, y=mx+c', 'x of point 1=0.04; y of point 1=-1.95; x of point 2=0.12; y of point 2=-5.84; y of another=-3.41', {'x of another point': '0.0700'}, dict(paper='Jun19 P1 08.2', marks=2)),
 ('Gradient, y=mx+c', 'Gradient=0.72; Intercept=4; y of another=16.56', {'x of another point': '17.44'}, dict(paper='Jun19 P3 01.3', marks=1, miss='Gradient=0.72', bad='Gradient=0; Intercept=4; y of another=3')),
 ('Gradient, y=mx+c', 'x of point 1=0; y of point 1=6; x of point 2=5; y of point 2=15', {'Gradient m (rate)': '1.8'}, dict(paper='Jun20 P1 06.2 (first line)', marks=1, bad='x of point 1=5; y of point 1=6; x of point 2=5; y of point 2=15')),
 ('Gradient, y=mx+c', 'x of point 1=5; y of point 1=15; x of point 2=100; y of point 2=42', {'Gradient m (rate)': '0.284'}, dict(paper='Jun20 P1 06.2 (second line)', marks=1)),
 ('% Uncertainty', 'Uncertainty=1; Number=1; Value=79', {'Percentage uncertainty': '1.27 %'}, dict(paper='Jun22 P3 02.2', marks=1, zero='Value', miss='Uncertainty=1')),
 # --- After the check on June 2021, 2023 and 2024 (each failed, or had no form, before)
 *[('Growth Rate Constant', 'Number at the start=119; Number at the end=387; Time counted=%s; Growth rate=0.097' % o, {'Time between': '12 ' + u}, dict(paper='Jun21 P3 04.4', marks=2) if o == 'days' else {}) for o, u in   # ln(387/119)/.097=12.158
   (('days', 'days'), ('minutes', 'min'), ('weeks', 'weeks'), ('years', 'years'))],
 ('Rate', 'Amount in=km; or the change=-14112; Time=26 years; Rate per=week', {'Rate': '-10.4 km2 week-1'}, dict(paper='Jun21 P2 10.2', marks=2)),       # 14112/(26*365/7)
 ('Rate', 'Amount in=\xb5m; Amount at start=19; Amount at end=4; Time=700 s; Rate per=min', {'Rate': '-1.286 \xb5m min-1'}, dict(paper='Jun21 P1 06.1', marks=2, acc=6)),
 ('Rate', 'Amount in=mm; or the change=38; Time=25 min; Rate per=s', {'Rate': '2.5x10-2 mm s-1'}, dict(paper='Jun23 P3 02.2', marks=2, acc=9)),
 ('Rate', 'Amount in=mm; or the change=5e3*2; Time=10 s; Rate per=s', {'Rate': '1000 mm s-1'}, {}),        # x leaves the x10 box: it was 5x10^32
 ('Rate', 'Amount in=mm; or the change=8e-3/2; Time=4 s; Rate per=s', {'Rate': '1x10-3 mm s-1'}, {}),
 ('Rate', 'Amount in=mm; or the change=(2e3+1e3)*2; Time=6 s; Rate per=s', {'Rate': '1000 mm s-1'}, {}),
 ('Compare % of Totals', 'Total of A=180; % of it=0.74 (0 to 1); Total of B=180; % of that=0.58 (0 to 1)', {'Difference': '28.8'}, dict(paper='Jun21 P2 06.4', marks=2)),
 ('Compare % of Totals', 'Total of A=180; % of it=0.74; Total of B=180; % of that=0.58', {'Difference': '0.288'}, dict(work=['% of it: 0.74 %. A proportion?', '% of that: 0.58 %. A proportion?'])),
 ('Hardy-Weinberg', 'Recessive feature=2/34 (0 to 1)', {'Aa, carriers: 2pq': '36.7 %'}, dict(bad='Recessive feature=2/34')),       # q=.2425, 2pq=.3674
 ('Hardy-Weinberg', 'Recessive feature=0.05', {'Allele a (recessive), q': '0.022'}, dict(work=['A proportion? Choose (0 to 1)'])),        # sqrt(.0005)
 ('% of a % of a %', 'Starting=229e6; First %=94; Of the start=the rest; then this % of it=61', {'Answer': '8.38x106'}, dict(paper='Jun23 P1 03.4', marks=1, work=['The rest: 100-94=6 %'])),
 ('% of a % of a %', 'Starting=229e6; First %=94; then this % of it=61', {'Answer': '1.31x108'}, dict(work=['of the first part, not of the rest'])),
 ('% of a % of a %', 'Starting=800; First %=97+0.5; Of the start=the rest', {'Answer': '20'}, dict(paper='Jun24 P1 09.1', marks=1, bad='Starting=800; First %=120; Of the start=the rest', miss='Starting=800; First %=20; Of that=the rest')),
 ('% of a % of a %', 'Starting=200; First %=50; then this % of it=20; Of that=the rest', {'Answer': '80'}, {}),       # 100, less 20 %
 ('How Many Times', 'The greater one=40; The other one=10; First: a %=9; Second: a %=1', {'Times greater (ratio)': '36 : 1'}, dict(paper='Jun21 P1 05.3', marks=1, miss='The greater one=40; The other one=10; First: a %=9', zero='Second: a %')),
 ('How Many Times', 'The greater one=40; The other one=10', {'Times greater (ratio)': '4 : 1'}, dict(work=['% of the same amount?'])),
 ('How Many Times', 'The greater one=12.48/0.096; The other one=0.72/0.024', {'to 2 s.f., as the data': '4.3 : 1'}, dict(paper='Jun21 P1 02.5', marks=2)),
 ('How Long ATP Lasts', 'Amount there is=5e-3; Rate it is used at=3.7', {'Time it lasts': '1.4 s'}, dict(paper='Jun23 P2 10.2', marks=1, unit='Amount there is=5 mmol kg-1; Rate it is used at=3.7', zero='Rate it is used at', miss='Rate it is used at=3.7', bad='Amount there is=-5; Rate it is used at=1')),       # 1.351
 ('Population Growth', 'Number at the start=1; Number at the end=9.144e8', {'Whole ones, at least': '30'}, dict(paper='Jun23 P3 03.3', marks=1)),        # 29.77
 ('Population Growth', 'Number at the start=1; Number at the end=6e8', {'Whole ones, at least': '30'}, dict(acc=7)),       # 29.16, not 29
 ('Generations, x Number', 'Number in the first=50; Each one produces=400; Fraction that breed=1/2; Which generation=5', {'Number in it': '8x1010'}, dict(paper='Jun21 P2 04.4', marks=3, acc=8, zero='Each one produces', miss='Number in the first=50', bad='Number in the first=50; Each one produces=400; Fraction that breed=2; Which generation=5')),
 ('Generations, x Number', 'Number in the first=50; Each one produces=3; Which generation=3', {'Number in it': '450'}, dict(work=['All the offspring were counted', 'multiplied 2 times'], bad='Number in the first=50; Each one produces=3; Which generation=2.5')),
 ('PCR: Copies of DNA', 'Number of cycles=50; Base pairs in each=12', {'Base pairs in all': '1.35x1016'}, dict(paper='Jun23 P2 09.3', marks=2, work=['Molecules at the start: 1'], zero='Number of cycles', miss='', bad='Number of cycles=-3')),
 ('PCR: Copies of DNA', 'Molecules at start=5; Copies at the end=4000', {'Number of cycles': '9.64', 'Whole ones, at least': '10'}, {}),      # ln 800/ln 2=9.644
 ('Restriction Fragments', 'The DNA=circular; Times it is cut=4', {'Fragments': '4'}, dict(paper='Jun24 P2 07.3', marks=1, zero='Times it is cut', miss='Times it is cut=4', bad='The DNA=circular; Times it is cut=1.5')),
 ('Restriction Fragments', 'The DNA=linear; Times it is cut=4', {'Fragments': '5'}, {}),
 ('Mass in a Solution', 'Concentration=2000 \xb5g dm-3; less the one=70 \xb5g dm-3; Volume=0.01; Mass in it=? \xb5g', {'Mass in it': '19.3 \xb5g'}, dict(paper='Jun23 P1 08.4', marks=2, zero='Volume', miss='Volume=0.01', bad='Concentration=-2; Volume=1')),
 ('Dose for Body Mass', 'Dose=2; Body mass in=g; Body mass=23; Conc. of solution=500', {'Volume to inject': '9.20x10-5 dm3'}, dict(paper='Jun21 P1 07.3', marks=2, acc=8, miss='Dose=2; Body mass=23')),
 ('Ejection Fraction', 'Volume when full=100; Ejection=0.45; Compared: full=120; Compared: EF=0.58', {'Stroke volume': '45 cm3', 'Compared: stroke vol.': '70 cm3', 'Change from that': '-35 %'}, dict(paper='Jun24 P1 08.3', marks=3, zero='Volume when full', miss='Ejection=0.45', bad='Volume when full=100; Ejection=45')),
 ('Ejection Fraction', 'Volume when full=100; Ejection=45 %; Compared: full=120; Compared: EF=58 %', {'Change from that': '-35.3 %'}, {}),
 ('Total of Many', 'Each has a=length; Number of them=34; Length of one=2; Each changes=-20', {'Total length': '5.44x10-2 mm'}, dict(paper='Jun24 P2 02.1', marks=2, acc=8)),
 ('Total of Many', 'Number of them=550; Number from each=20000; Mass of one=0.77; % that count=79; Total mass=? kg', {'Total mass': '6.7 kg'}, dict(paper='Jun24 P2 05.3', marks=2, zero='Mass of one', miss='Number of them=550', bad='Number of them=550; Mass of one=1; Each changes=-120')),      # 6.691
 ('In Proportion', "Control's reading=0.7; Reading that is known=2.7; Its amount=68; The other reading=1.7", {'Amount or % for it': '34'}, dict(paper='Jun23 P3 04.3', marks=2, miss='Reading that is known=2.7', bad="Control's reading=2.7; Reading that is known=2.7; Its amount=68; The other reading=1.7")),
 ('In Proportion', 'Reading that is known=4.0; Its amount=60; The other reading=2.0', {'Amount or % for it': '30'}, dict(work=['No control was taken away'])),
 ('Index of Diversity', 'The question=N and; All organisms=624; Sn(n-1)=64792', {'Index of diversity': '6'}, dict(paper='Jun23 P3 05.1', marks=1, bad='The question=N and; All organisms=10; Sn(n-1)=200', miss='The question=N and; All organisms=10')),       # 624*623/64792=6.0000
 ('Genetic Cross', 'Parent 1, gene A=Aa; Parent 2, gene A=Aa; Second gene=yes; Parent 1, gene B=BB; Parent 2, gene B=bb; Offspring=not AA', {'Genotypes': '2 AaBb : 1 aaBb', 'Phenotype ratio': '2 : 1'}, dict(paper='Jun24 P2 04.4', marks=3, work=['AA does not live'])),
 ('Genetic Cross', 'Parent 1, gene A=Aa; Parent 2, gene A=Aa; Offspring=not aa; Number that live=90', {'Genotypes': '1 AA : 2 Aa', 'Phenotype ratio': '1'}, dict(bad='Parent 1, gene A=aa; Offspring=not aa')),
 ('Sex-Linked Cross', 'Mother=X(A)X(A); Father=X(a)Y; The condition=codominant; Second gene=F-; Mother, gene F=Ff; Father, gene F=ff', {'Phenotype ratio': '1 : 1 : 1 : 1', 'Daughter, hidden': '1/4, 25 %', 'Daughter, A and a show': '1/4, 25 %', 'Son, hidden': '1/4, 25 %', 'Son, A shows': '1/4, 25 %'},
  dict(paper='Jun23 P2 04.3', marks=3, work=['X(A)X(a)Ff: 1/4', 'X(A)X(a)ff: 1/4', 'X(A)YFf: 1/4', 'X(A)Yff: 1/4'])),
 ('Sex-Linked Cross', 'Mother=X(A)X(a); Father=X(A)Y; The condition=codominant', {'Phenotype ratio': '1 : 1 : 1 : 1', 'Daughter, A shows': '1/4, 25 %', 'Son, a shows': '1/4, 25 %'}, {}),
 ('Sex-Linked Cross', 'Mother=X(A)X(a); Father=X(A)Y; Second gene=ff; Mother, gene F=FF; Father, gene F=FF', {'Phenotype ratio': '2 : 1 : 1', 'Son, with it': '1/4, 25 %'}, {}),
 ('Sex-Linked Cross', 'Mother=X(A)X(a); Father=X(A)Y; Second gene=ff; Mother, gene F=Ff; Father, gene F=Ff', {'Phenotype ratio': '6 : 2 : 3 : 2 : 3'}, {}),       # daughters 6 show nothing, 2 hidden; sons 3, 2 hidden, 3
 ('Do SD Bars Overlap?', 'The question=1 SD, bars; Mean of A=16.6; SD, 2 SD or SE of A=2.4; Mean of B=13.4; SD, 2 SD or SE of B=2.2', {'The bars': 'overlap', 'A': '11.8 to 21.4', 'B': '9 to 17.8'}, dict(paper='Jun23 P1 05.5', marks=2, work=['twice the SD'])),
 ('Water Potential', 'Solute potential=-300; Pressure=100', {'Water potential psi': '-200 kPa'}, dict(bad='Water potential=200; Pressure=100')),
 ('Production: NPP=GPP-R', 'Gross=100; Respiration=150', {'Net production, NPP': '-50 kJ m-2 year-1'}, dict(work=['more is lost than there is'])),
 ('Consumers: N=I-(F+R)', 'Ingested=100; Faeces=60; Respiration=50', {'Net production, N': '-10 kJ m-2 year-1'}, dict(work=['more is lost than there is'])),
 ('Which Test?', 'The data=numbers; Compared=expected', {'Statistical test': 'Chi-squared'}, dict(miss='', bad='The data=numbers')),
 ('Chi2: Ratio', 'Second=a ratio', {'Chi-squared': '2.000'}, dict(table=[['20', '30'], ['30', '30']], work=['taken as a ratio and scaled: 60 became 50'])),       # 25 each: 1+1
 ('Counting Cells', 'Cells or colonies=50; Volume counted=0.1', {'Cells in the original': '500 per cm3'}, dict(work=['Dilution factor counted: 1'])),
 ('% Uncertainty', 'Uncertainty=1; Value=4', {'Percentage uncertainty': '25 %'}, dict(paper='Jun24 P1 03.5', marks=2)),
 ('Potometer, Bubble', 'Diameter=2; Distance=10; Time=2 weeks; Rate per=week', {'Rate': '15.7 mm3 week-1'}, {}),       # pi*10/2
 ('Total=RatexAreaxTime', 'Amount in=mg; Rate for=g; and per=week; Rate=2.0; Mass=3.0; Time=14 days', {'Total': '12 mg'}, {}),
 ('Dose for Body Mass', 'Dose=5.0; Body mass in=kg; Body mass=82', {'Mass of drug': '0.41 g'}, {}),
 ('Sex-Linked Cross', 'Mother=X(a)X(a); Father=X(a)Y; Second gene=F-; Mother, gene F=ff; Father, gene F=ff', {'Phenotype ratio': '1 : 1', 'Son, with it': '1/2, 50 %'}, {}),
 # --- The third round: June 2017 and 2018, and two others worked by hand for each
 ('Population Growth', 'Number at the start=1; Time for=8 h; 1st division=24 h; Time=3 days; Volume of them=4.2e-3 mm3', {'Number at the end': '128', 'Mean volume of one': '3.3x10-5 mm3'}, dict(paper='Jun17 P1 02.4', marks=2)),        # 1+48/8=7
 ('Population Growth', 'Number at the start=1; Time for=8 h; Time=3 days', {'Number at the end': '512'}, dict(work=['the first too'])),
 ('Population Growth', 'Number at the start=10; Time for=20; 1st division=60; Time=3', {'Number at the end': '1280'}, dict(bad='Number at the start=10; Time for=20; 1st division=300; Time=3')),        # 1+120/20=7
 ('Population Growth', 'Number at the start=1; Time for=12 h; 1st division=30 h; Time=54 h', {'Number at the end': '8'}, {}),         # 1+24/12=3
 ('Genetic Cross', 'Parent 1, gene A=aa; Parent 2, gene A=Aa; Second gene=yes; Parent 1, gene B=bb; Parent 2, gene B=Bb; One gene=bb hides', {'Phenotype ratio': '1 : 2 : 1', 'Phenotype bb': '1/2, 50 %'}, dict(paper='Jun17 P2 07.4', marks=3)),
 ('Genetic Cross', 'Second gene=yes; One gene=bb hides', {'Phenotype ratio': '9 : 4 : 3'}, dict(work=['added together'])),
 ('Genetic Cross', 'Second gene=yes; One gene=B hides', {'Phenotype ratio': '12 : 3 : 1'}, {}),
 ('Genetic Cross', 'Second gene=yes; One gene=aa hides', {'Phenotype ratio': '9 : 3 : 4'}, {}),
 ('Genetic Cross', 'Second gene=yes; One gene=A hides', {'Phenotype ratio': '12 : 3 : 1'}, {}),
 ('Genetic Cross', 'Second gene=yes; One gene=A and B', {'Phenotype ratio': '9 : 7'}, dict(bad='Second gene=yes; One gene=A and B; Alleles=codominant')),
 ('Genetic Cross', 'Second gene=yes', {'Phenotype ratio': '9 : 3 : 3 : 1'}, dict(work=['neither gene hides the other'])),
 ('Hardy-Weinberg', 'Dominant=36', {'Aa, carriers: 2pq': '32 %'}, dict(paper='Jun17 P2 07.5', marks=2, work=['taken as: dominant feature'])),        # q=.8
 ('Hardy-Weinberg', 'Recessive feature=36', {'Aa, carriers: 2pq': '48 %'}, dict(work=['36 taken as: recessive feature'])),
 ('Hardy-Weinberg', 'Dominant=75', {'Aa, carriers: 2pq': '50 %'}, {}),
 ('Percentage Change', 'Original=5.4e6; One more every=30', {'Percentage change': '19 %'}, dict(paper='Jun17 P2 10.1', marks=2, acc=0, bad='Original=5.4e6; New=6e6; One more every=30')),       # 1051200/5.4e6
 ('Percentage Change', 'Original=200; New=260; Years=5', {'Percentage change': '30 %', 'Mean % each year': '6.0 %'}, dict(acc=0)),
 ('Percentage Change', 'Original=1000000; One more every=315.36', {'Percentage change': '10 %'}, dict(acc=0)),       # 100000 more
 ('Rate', 'Amount in=µg; or the change=12; Time=4; Also for=mm2; Mass or=3', {'Rate for each': '1.0 µg mm-2 min-1'}, dict(acc=0)),
 ('Potometer, Bubble', 'Diameter=1.0; Distance=50; Time=5; Also for=mm2; Mass or=10', {'Rate for each': '0.79 mm3 mm-2 min-1'}, dict(acc=0)),
 ('Cardiac Output', 'Time of one beat=800', {'Heart rate': '0.0750 min-1'}, dict(work=['Check the unit: Time of one beat=800 s'])),
 ('Potometer, Bubble', 'or its radius=0.50; Distance=50; Time=5', {'Volume': '39 mm3'}, {}),       # pi*.25*50
 ('PCR: Copies of DNA', 'Number of cycles=10', {'Copies at the end': '1024'}, dict(bad='Number of cycles=20.5')),
 ('Allele Frequencies', 'Number with AA=50; Number with Aa=10; Number with aa=40', {'Allele A, p': '0.55', 'Expected Aa': '49.5'}, dict(work=["don't fit Hardy-Weinberg"])),       # chi2 63.7
 ('Allele Frequencies', 'Number with AA=38; Number with Aa=44; Number with aa=18', {'Allele A, p': '0.6', 'Expected Aa': '48'}, dict(work=['fit those expected'])),       # chi2 0.69
 # as many figures as the data have, though the volume is a whole number (10 of 0.50 is 5.0)
 ('Dilution, Stock', 'Conc. of stock=1.00; Conc. wanted=0.50; Total=10', {'Volume of stock': '5.0 cm3'}, dict(work=['=5=5.0 cm3'])),
 # --- What an independent check found (Dec 2026): each showed something wrong before
 # a dilution factor under 1 is the dilution itself: 0.0001 for 1 in 10000 gave an answer 10^8 times too small
 ('Counting Cells', 'Cells or colonies=36; Volume counted=0.20; Dilution factor=1e4', {'Cells in the original': '1800000 per cm3'}, dict(bad='Cells or colonies=36; Volume counted=0.20; Dilution factor=0.0001')),
 ('Counting Cells', 'Cells or colonies=36; Volume counted=0.20; Dilution factor=; Cells in the original=9000', {'Dilution factor': '50'}, dict(bad='Cells or colonies=36; Volume counted=0.20; Dilution factor=; Cells in the original=90')),      # 9000x0.2/36; 90: 0.5
 ('Dilution, Stock', 'Total=50; Dilution factor=50', {'Volume of stock': '1.0 cm3', 'Volume of water': '49 cm3'}, dict(bad='Total=50; Dilution factor=0.02')),
 # a mean, a median and a range: one decimal place more than the data at most, and never fewer than the data
 ('Mean and SD', '', {'Mean': '4.8', 'Standard deviation': '1.47', 'Standard error': '0.601', 'Median': '4.5', 'Mode': '4', 'Range': '4'}, dict(table=[['3'], ['5'], ['4'], ['4'], ['7'], ['6']])),      # 29/6, sqrt(10.8333/5)
 ('Mean and SD', '', {'Mean': '0.317', 'Standard deviation': '0.0344', 'Median': '0.315', 'Mode': 'none', 'Range': '0.09'}, dict(table=[['0.31'], ['0.27'], ['0.36'], ['0.32'], ['0.35'], ['0.29']])),      # 1.90/6
 ('Mean and SD', '', {'Mean': '2.67', 'Standard deviation': '0.577', 'Median': '3', 'Range': '1'}, dict(table=[['2.0'], ['3.0'], ['3.0']])),      # typed to 0.1: 8/3 to 0.01
 ('Mean and SD', '', {'Mean': '6.1', 'Standard deviation': '648', 'Median': '3.6', 'Range': '1295.7'}, dict(table=[['-640.5'], ['655.2'], ['3.6']])),      # (the range was 1300)
 # equal means: the working divides by the root of 1/3+4/3
 ('t-Test, Unpaired', '', {'t': '0', 'Degrees of freedom': '4', 'Critical value': '2.776', 'Result': 'not significant'}, dict(work=['={0}/{1.291}=0'], table=[['7.0', '6.0'], ['9.0', '8.0'], ['8.0', '10.0']])),
 # 60/2.50 s comes out as 24, but it is no count: three figures from three
 ('Pulmonary Ventilation', 'Time of one breath=2.50; Tidal=0.685', {'Breathing rate': '24 min-1', 'Pulmonary ventilation': '16.4 dm3 min-1'}, {}),      # 16.44
 ('Cardiac Output', 'Time of one beat=0.75; Stroke=68.2', {'Heart rate': '80 min-1', 'Cardiac output': '5460 cm3 min-1'}, {}),      # 5456
 # paired data and correlations ask for the pairs, not for all the values
 ('Which Test?', 'The data=measurements; The two=the same; Number of pairs=12', {'Statistical test': "Student's t-test (paired)", 'Degrees of freedom': '11'}, dict(bad='The data=measurements; The two=the same; Number of pairs=1')),
 ('Which Test?', 'The data=2 measured; The link=a straight; Number of pairs=14', {'Statistical test': 'Correlation coefficient (r)', 'Degrees of freedom': '12'}, dict(bad='The data=2 measured; The link=a straight; Number of pairs=2')),
 ('Which Test?', 'The data=2 measured; The link=only; Number of pairs=9', {'Statistical test': 'Correlation coefficient (rs)'}, dict(work=['Look up n=9 pairs'])),
 ('Which Test?', 'The data=measurements; The two=the same; The data=2 measured; The link=a straight; Number of pairs=14', {'Degrees of freedom': '12'}, {}),      # the row of the choice before has gone
]
# Edexcel (9BI0, 9BN0) and OCR A (H420): names and fields as that board has them. Own numbers; the values are v210bio_check.py's, worked out there apart from CG100+
CASES += [
 ('Temperature, Q10', 'Rate at the lower=2.4; Rate at the higher=5.4', {'Q10': '2.3'}, dict(board=['Edexcel', 'OCR'], work=['No temperatures: the rates are taken as 10'], zero='Rate at the lower', miss='Rate at the lower=2.4', bad='Rate at the lower=2.4; Rate at the higher=-5.4')),
 ('Temperature, Q10', 'Q10=2.1; Rate at the lower=0.85', {'Rate at the higher T': '1.8'}, dict(board=['Edexcel', 'OCR'])),
 ('Temperature, Q10', 'Q10=1.8; Rate at the higher=4.50', {'Rate at the lower T': '2.5'}, dict(board=['Edexcel', 'OCR'], bad='Rate at the lower=2.4; Rate at the higher=5.4; Lower=30; Higher=20')),
 ('Temperature, Q10', 'Rate at the lower=12.0; Lower=15; Rate at the higher=31.0; Higher=32', {'Q10': '1.75'}, dict(board=['Edexcel', 'OCR'], miss='Rate at the lower=12.0; Rate at the higher=31.0; Higher=32')),
 ('Temperature, Q10', 'Q10=2.00; Rate at the lower=3.00; Lower=20; Higher=35', {'Rate at the higher T': '8.49'}, dict(board=['Edexcel', 'OCR'])),
 ('Temperature, Q10', 'Q10=2.50; Rate at the lower=3.00; Rate at the higher=9.00; Lower=20', {'Higher temperature': '32.0 °C'}, dict(board=['Edexcel', 'OCR'])),
 ('Rf Value', 'Moved by solute=5.1 cm; Moved by solvent=8.4 cm', {'Rf': '0.61'}, dict(board=['Edexcel', 'OCR'], unit='Moved by solute=51 mm; Moved by solvent=0.084 m', zero='Moved by solvent', miss='Moved by solute=5.1', bad='Moved by solute=9 cm; Moved by solvent=8.4 cm', work=['solute'])),
 ('Rf Value', 'Rf=0.64; Moved by solvent=9.5 cm', {'Moved by solute': '6.1 cm'}, dict(board=['Edexcel', 'OCR'])),
 ('Rf Value', 'Rf=0.250; Moved by solute=2.35 cm', {'Moved by solvent': '9.40 cm'}, dict(board=['Edexcel', 'OCR'], bad='Rf=1.2; Moved by solute=2.35')),
 ('Rf Value', 'Moved by solute=88 mm; Moved by solvent=112 mm', {'Rf': '0.786'}, dict(board=['Edexcel', 'OCR'])),
 ('Rf Value', 'Moved by solute=0.40 cm; Moved by solvent=10.0 cm', {'Rf': '0.040'}, dict(board=['Edexcel', 'OCR'])),
 ('Calibration Line', 'Conc. at point 1=0; Reading at point 1=0.05; Conc. at point 2=2.0; Reading at point 2=0.85; Reading of the sample=0.41', {'Conc. of the sample': '0.90 mol dm-3'}, dict(board=['Edexcel', 'OCR'], miss='Conc. at point 1=0; Reading at point 1=0.05; Reading of the sample=0.41', bad='Conc. at point 1=2; Reading at point 1=0.05; Conc. at point 2=2.0; Reading at point 2=0.85; Reading of the sample=0.41')),
 ('Calibration Line', 'Concentrations in=g dm; Conc. at point 1=1.00; Reading at point 1=0.120; Conc. at point 2=5.00; Reading at point 2=0.640; Reading of the sample=0.315', {'Conc. of the sample': '2.50 g dm-3'}, dict(board=['Edexcel', 'OCR'], zero='Reading of the sample=-0.1; Conc. at point 1=1; Reading at point 1=0.1; Conc. at point 2=2; Reading at point 2=0.2')),
 ('Calibration Line', 'Concentrations in=%; Conc. at point 1=0.10; Reading at point 1=0.92; Conc. at point 2=0.50; Reading at point 2=0.32; Reading of the sample=0.56', {'Conc. of the sample': '0.34 %'}, dict(board=['Edexcel', 'OCR'])),
 ('Calibration Line', 'Concentrations in=cells; Conc. at point 1=0; Reading at point 1=0; Conc. at point 2=4.0e6; Reading at point 2=0.800; Reading of the sample=0.350', {'Conc. of the sample': '1.8x106 per cm3'}, dict(board=['Edexcel', 'OCR'])),
 ('Calibration Line', 'Concentrations in=units; Conc. at point 1=2.0; Reading at point 1=0.30; Conc. at point 2=8.0; Reading at point 2=1.20; Conc. of the sample=5.0', {'Reading of the sample': '0.75'}, dict(board=['Edexcel', 'OCR'])),
 ('Calibration Line', 'Concentrations in=g dm; Conc. at point 1=1.00; Reading at point 1=0.200; Conc. at point 2=3.00; Reading at point 2=0.600; Reading of the sample=0.750', {'Conc. of the sample': '3.75 g dm-3'}, dict(board=['Edexcel', 'OCR'], work=['outside the two points'])),
 ('Vitamin C, DCPIP', 'Standard: conc.=1.00; Standard: volume=1.50; Juice: volume=3.20; Volume of the drink=250', {'Juice: conc.': '0.469 mg cm-3', 'Vitamin C in it': '117 mg'}, dict(board='Edexcel', zero='Juice: volume', miss='Standard: conc.=1.0; Standard: volume=1.5', bad='Standard: conc.=1.0; Standard: volume=-1.5; Juice: volume=3.2')),
 ('Vitamin C, DCPIP', 'Standard: conc.=2.00 g dm-3; Standard: volume=1.25; Juice: volume=4.60', {'Juice: conc.': '0.543 mg cm-3'}, dict(board='Edexcel', unit='Standard: conc.=2000 mg dm-3; Standard: volume=1250 mm3; Juice: volume=0.00460 dm3')),
 ('Vitamin C, DCPIP', 'Standard: conc.=0.10 %; Standard: volume=2.0; Juice: volume=0.80', {'Juice: conc.': '2.5 mg cm-3'}, dict(board='Edexcel')),
 ('Vitamin C, DCPIP', 'Juice: conc.=0.350; Standard: conc.=1.00; Standard: volume=1.40', {'Juice: volume used': '4.00 cm3'}, dict(board='Edexcel')),
 ('Vitamin C, DCPIP', 'Juice: conc.=0.350; Juice: volume=2.50; Standard: volume=1.75', {'Standard: conc.': '0.500 mg cm-3'}, dict(board='Edexcel')),
 ('Vitamin C, DCPIP', 'Juice: conc.=0.350; Juice: volume=2.50; Standard: conc.=0.500; Vitamin C in it=70.0', {'Standard: volume used': '1.75 cm3', 'Volume of the drink': '200 cm3'}, dict(board='Edexcel')),
 ('Magnification', 'Size of image=36; Size of real object=24', {'Magnification': '1500'}, dict(board=['Edexcel', 'OCR'], unit='Size of image=3.6 cm; Size of real object=0.024 mm', zero='Size of real object', miss='Size of image=36', bad='Size of image=-36; Size of real object=24', work=['real size'])),
 ('Magnification', 'Size of image=42.0; Magnification=1500', {'Size of real object': '28.0 µm'}, dict(board=['Edexcel', 'OCR'])),
 ('Magnification', 'Size of real object=7.5; Magnification=400', {'Size of image': '3.0 mm'}, dict(board=['Edexcel', 'OCR'])),
 ('Magnification', 'Size of image=15 mm; Size of real object=300 nm', {'Magnification': '50000'}, dict(board=['Edexcel', 'OCR'])),
 ('Magnification', 'Size of image=45.0; Magnification=9000; Uncertainty, ruler=0.5', {'Size of real object': '5.00 µm', 'Uncertainty, size ±': '0.056 µm'}, dict(board=['Edexcel', 'OCR'])),
 ('Scale Bar', 'Scale bar, m=18; Scale bar, its=5; Size of image=63', {'Magnification': '3600', 'Size of real object': '17.5 µm'}, dict(board=['Edexcel', 'OCR'], unit='Scale bar, m=1.80 cm; Scale bar, its=0.00500 mm; Size of image=6.30 cm', zero='Scale bar, its', miss='Scale bar, m=18', bad='Scale bar, m=18; Scale bar, its=-5')),
 ('Scale Bar', 'Scale bar, m=24.0; Scale bar, its=0.500 µm; Size of real object=1.20', {'Magnification': '48000', 'Size of image': '57.6 mm'}, dict(board=['Edexcel', 'OCR'])),
 ('Scale Bar', 'Magnification=2500; Scale bar, its=10', {'Scale bar, measured': '25.0 mm'}, dict(board=['Edexcel', 'OCR'])),
 ('Scale Bar', 'Magnification=2500; Scale bar, m=15', {'Scale bar, its label': '6.00 µm'}, dict(board=['Edexcel', 'OCR'])),
 ('Scale Bar', 'Scale bar, m=32.0; Scale bar, its=200 nm; Size of image=55.0', {'Magnification': '1.60x105', 'Size of real object': '0.344 µm'}, dict(board=['Edexcel', 'OCR'])),
 ('Eyepiece Graticule', 'Stage divisions=10; Same, in eyepiece=40; Object, in eyepiece=14', {'One eyepiece division': '2.50 µm', 'Size of real object': '35.0 µm'}, dict(board=['Edexcel', 'OCR'], zero='Same, in eyepiece', miss='Stage divisions=10', bad='Stage divisions=10; Same, in eyepiece=-40')),
 ('Eyepiece Graticule', 'One stage division=0.1; Stage divisions=2; Same, in eyepiece=80; Object, in eyepiece=22', {'One eyepiece division': '2.50 µm', 'Size of real object': '55.0 µm'}, dict(board=['Edexcel', 'OCR'], unit='One stage division=100 µm; Stage divisions=2; Same, in eyepiece=80; Object, in eyepiece=22')),
 ('Eyepiece Graticule', 'Stage divisions=25; Same, in eyepiece=100', {'One eyepiece division': '2.50 µm'}, dict(board=['Edexcel', 'OCR'])),
 ('Eyepiece Graticule', 'Stage divisions=8; Same, in eyepiece=50; Object, in eyepiece=37.5', {'One eyepiece division': '1.60 µm', 'Size of real object': '60.0 µm'}, dict(board=['Edexcel', 'OCR'])),
 ('Eyepiece Graticule', 'One stage division=10 µm; Stage divisions=6; Same, in eyepiece=24; Object, in eyepiece=9', {'Size of real object': '22.5 µm'}, dict(board=['Edexcel', 'OCR'])),
 ('Mitotic Index', 'Cells in mitosis=18; Total cells=240', {'Mitotic index': '7.50 %'}, dict(board=['Edexcel', 'OCR'], zero='Total cells', miss='Cells in mitosis=18', bad='Cells in mitosis=250; Total cells=240')),
 ('Mitotic Index', 'Cells in mitosis=0; Total cells=240', {'Mitotic index': '0 %'}, dict(board=['Edexcel', 'OCR'])),
 ('Mitotic Index', 'Mitotic index=12.5; Total cells=320', {'Cells in mitosis': '40'}, dict(board=['Edexcel', 'OCR'], unit='Mitotic index=0.125 (0 to 1); Total cells=320', bad='Mitotic index=112; Total cells=320')),
 ('Mitotic Index', 'Mitotic index=6.00; Cells in mitosis=27', {'Total cells seen': '450'}, dict(board=['Edexcel', 'OCR'])),
 ('Mitotic Index', 'Cells in mitosis=9; Total cells=150; Length of cell=22.0', {'Mitotic index': '6 %', 'Time in the stage': '1.32 h'}, dict(board=['Edexcel', 'OCR'], bad='Cells in mitosis=-9; Total cells=150')),
 ('Mitotic Index', 'Mitotic index=5.0; Time in the stage=1.2', {'Length of cell cycle': '24 h'}, dict(board=['Edexcel', 'OCR'])),
 ('Counting Cells', 'Cells or colonies=36; or square=0.2; Depth=0.1; Dilution=10', {'Volume counted': '4.0x10-6 cm3', 'Cells in original': '9.0x107 per cm3'}, dict(board=['Edexcel', 'OCR'], unit='Cells or colonies=36; or square=200 µm; Depth=0.01 cm; Dilution=10', zero='Depth', miss='Cells or colonies=36; or square=0.2', bad='Cells or colonies=36; or square=-0.2; Depth=0.1')),
 ('Counting Cells', 'Cells or colonies=7.5; or square=0.05; Depth=0.1', {'Cells in original': '3.0x107 per cm3'}, dict(board=['Edexcel', 'OCR'])),
 ('Counting Cells', 'Cells or colonies=128; or square=1; Depth=0.1; Dilution=100; Whole volume=250', {'Cells in original': '1.3x108 per cm3', 'Cells in all of it': '3.2x1010'}, dict(board=['Edexcel', 'OCR'])),
 ('Counting Cells', 'Cells or colonies=63; Volume counted=0.1; Dilution=10000', {'Cells in original': '6.3x106 per cm3'}, dict(board=['Edexcel', 'OCR'])),
 ('Counting Cells', 'Cells or colonies=63; Volume counted=0.1; Dilution=10000; Cells in original=? CFU cm-3', {'Cells in original': '6.3x106 CFU cm-3'}, dict(board='OCR')),
 ('Counting Cells', 'Cells or colonies=41; Volume counted=0.20; Dilution=1000000; Cells in original=? PFU cm-3', {'Cells in original': '2.1x108 PFU cm-3'}, dict(board='OCR')),
 ('Counting Cells', 'Cells in original=5.0e4; Volume counted=0.10; Dilution=100', {'Cells or colonies': '50'}, dict(board=['Edexcel', 'OCR'])),
 ('Water Potential', 'Osmotic potential=-820; Turgor pressure=310', {'Water potential psi': '-510 kPa'}, dict(board='Edexcel', unit='Osmotic potential=-0.820 MPa; Turgor pressure=0.310 MPa', miss='Osmotic potential=-820', bad='Osmotic potential=820; Turgor pressure=310', zero='Turgor pressure=310; Water potential=400')),
 ('Water Potential', 'Water potential=0; Osmotic potential=-640', {'Turgor pressure P': '640 kPa'}, dict(board='Edexcel')),
 ('Water Potential', 'Water potential=-450; Turgor pressure=0', {'Osmotic potential pi': '-450 kPa'}, dict(board='Edexcel')),
 ('Water Potential', 'Osmotic potential=-700; Turgor pressure=250; psi of the other=-600', {'Water potential psi': '-450 kPa', 'Water moves': 'to the other side'}, dict(board='Edexcel')),
 ('Water Potential', 'Osmotic potential=-300; Turgor pressure=400', {'Water potential psi': '100 kPa'}, dict(board='Edexcel', work=['Over 0: is a minus missing?'])),
 ('Water Potential', 'Water potential=-1.2 MPa; Osmotic potential=-1.5 MPa', {'Turgor pressure P': '300 kPa'}, dict(board='Edexcel')),
 ('Tensile Strength', 'Mass that breaks=350; Diameter=0.25', {'Force that breaks it': '3.43 N', 'Tensile strength': '70 MPa'}, dict(board='Edexcel', unit='Mass that breaks=0.350 kg; Diameter=250 µm', zero='Diameter', miss='Fibres side=2', bad='Mass that breaks=350; Diameter=-0.25')),
 ('Tensile Strength', 'Force that breaks=12.0; Area of one=0.0800', {'Tensile strength': '150 MPa'}, dict(board='Edexcel', unit='Force that breaks=12.0; Area of one=0.000800 cm2')),
 ('Tensile Strength', 'Mass that breaks=1.20 kg; Fibres side=5; Diameter=0.150', {'Tensile strength': '133 MPa'}, dict(board='Edexcel')),
 ('Tensile Strength', 'Tensile strength=40.0; Area of one=0.0500', {'Force that breaks it': '2.00 N'}, dict(board='Edexcel')),
 ('Tensile Strength', 'Tensile strength=5.00e7 N m-2; Force that breaks=2.50', {'Area of one fibre': '0.0500 mm2', 'Diameter of a fibre': '0.252 mm'}, dict(board='Edexcel')),
 ("Fick's Law", 'Surface area=60.0; Conc. difference=0.400; Thickness=2.00', {'Rate of diffusion': '12.0'}, dict(board='Edexcel', zero='Thickness', miss='Surface area=60.0; Thickness=2.0', bad='Surface area=60.0; Conc. difference=-0.4; Thickness=2.0')),
 ("Fick's Law", 'Work out=how; Area: times=3; Difference: times=0.5; Thickness: times=0.25', {'Rate: times': '6'}, dict(board='Edexcel', zero='Thickness: times', miss='Work out=how', bad='Work out=how; Area: times=-3')),
 ("Fick's Law", 'Work out=how; Area: times=2; Rate: times=5; Difference: times=1', {'Thickness: times': '0.400'}, dict(board='Edexcel', miss='Work out=how; Area: times=2; Rate: times=5')),
 ("Fick's Law", 'Work out=how; Thickness: times=0.4', {'Rate: times': '2.50'}, dict(board='Edexcel', work=['Left empty: taken as unchanged'])),
 ("Fick's Law", 'Rate of diffusion=9.00; Diffusion constant=1.50; Surface area=12.0; Thickness=0.500', {'Conc. difference': '0.250'}, dict(board='Edexcel')),
 ("Fick's Law", 'Rate of diffusion=9.00; Conc. difference=0.250; Thickness=0.500', {'Surface area': '18.0'}, dict(board='Edexcel')),
 ("Fick's Law", 'Rate of diffusion=9.00; Conc. difference=0.250; Surface area=0.500; Diffusion constant=2', {'Thickness': '0.0278'}, dict(board='Edexcel')),
 ('BMI, Waist-to-Hip', 'Body mass=68; Height=1.70', {'Body mass index, BMI': '23.5 kg m-2'}, dict(board='Edexcel', unit='Body mass=68; Height=170 cm', zero='Height', miss='Body mass=68', bad='Body mass=68; Height=-1.7')),
 ('BMI, Waist-to-Hip', 'Waist=81; Hip=95', {'Waist-to-hip ratio': '0.853'}, dict(board='Edexcel', unit='Waist=0.810 m; Hip=95.0 cm', zero='Hip')),
 ('BMI, Waist-to-Hip', 'Body mass index=24.0; Height=1.65', {'Body mass': '65.3 kg'}, dict(board='Edexcel')),
 ('BMI, Waist-to-Hip', 'Body mass index=31.5; Body mass=92.0', {'Height': '1.71 m'}, dict(board='Edexcel')),
 ('BMI, Waist-to-Hip', 'Body mass=54.5; Height=1.58; Waist=70.5; Hip=92.0', {'Body mass index, BMI': '21.8 kg m-2', 'Waist-to-hip ratio': '0.766'}, dict(board='Edexcel')),
 ('BMI, Waist-to-Hip', 'Waist-to-hip=0.900; Hip=104', {'Waist': '93.6 cm'}, dict(board='Edexcel')),
 ('BMI, Waist-to-Hip', 'Waist-to-hip=0.750; Waist=69.0', {'Hip': '92.0 cm'}, dict(board='Edexcel')),
 ('Minute Ventilation', 'Breathing rate=16; Tidal volume=0.48', {'Minute ventilation': '7.7 dm3 min-1'}, dict(board='Edexcel', unit='Breathing rate=16; Tidal volume=480 cm3', zero='Tidal volume', miss='Tidal volume=0.48', bad='Breathing rate=-16; Tidal volume=0.48')),
 ('Minute Ventilation', 'Time of one=4.0; Tidal volume=0.550', {'Breathing rate': '15 min-1', 'Minute ventilation': '8.250 dm3 min-1'}, dict(board='Edexcel')),
 ('Minute Ventilation', 'Minute ventilation=9.00; Breathing rate=15', {'Tidal volume': '0.600 dm3'}, dict(board='Edexcel')),
 ('Minute Ventilation', 'Minute ventilation=42.0; Tidal volume=1.75', {'Breathing rate': '24.0 min-1'}, dict(board='Edexcel')),
 ('Minute Ventilation', 'Breathing rate=30; Tidal volume=2.10', {'Minute ventilation': '63.0 dm3 min-1'}, dict(board='Edexcel')),
 ('Ventilation Rate', 'Breathing rate=16; Tidal volume=0.48', {'Ventilation rate': '7.7 dm3 min-1'}, dict(board='OCR', unit='Breathing rate=16; Tidal volume=480 cm3', zero='Tidal volume', miss='Tidal volume=0.48', bad='Breathing rate=-16; Tidal volume=0.48')),
 ('Ventilation Rate', 'Time of one=4.0; Tidal volume=0.550', {'Breathing rate': '15 min-1', 'Ventilation rate': '8.250 dm3 min-1'}, dict(board='OCR')),
 ('Ventilation Rate', 'Ventilation rate=9.00; Breathing rate=15', {'Tidal volume': '0.600 dm3'}, dict(board='OCR')),
 ('Ventilation Rate', 'Ventilation rate=42.0; Tidal volume=1.75', {'Breathing rate': '24.0 min-1'}, dict(board='OCR')),
 ('Ventilation Rate', 'Breathing rate=30; Tidal volume=2.10', {'Ventilation rate': '63.0 dm3 min-1'}, dict(board='OCR')),
 ('Index of Diversity', '', {'Index of diversity': '2.50', 'Species richness': '3'}, dict(board='Edexcel', table=[['6'], ['3'], ['1']], miss=[['6']], bad=[['6'], ['-3']], zero=[['0'], ['0']])),
 ("Simpson's Index", '', {"Simpson's Index, D": '0.540', 'Species richness': '3'}, dict(board='OCR', table=[['6'], ['3'], ['1']], miss=[['6']], bad=[['6'], ['-3']], zero=[['0'], ['0']])),
 ('Index of Diversity', '', {'Index of diversity': '2.92', 'Species richness': '5'}, dict(board='Edexcel', table=[['24'], ['11'], ['0'], ['7'], ['3'], ['1']])),
 ("Simpson's Index", '', {"Simpson's Index, D": '0.643', 'Species richness': '5'}, dict(board='OCR', table=[['24'], ['11'], ['0'], ['7'], ['3'], ['1']])),
 ('Index of Diversity', '', {'Index of diversity': '4.27', 'Species richness': '4'}, dict(board='Edexcel', table=[['12'], ['12'], ['12'], ['12']])),
 ("Simpson's Index", '', {"Simpson's Index, D": '0.750', 'Species richness': '4'}, dict(board='OCR', table=[['12'], ['12'], ['12'], ['12']])),
 ('Index of Diversity', '', {'Index of diversity': '11.7', 'Species richness': '20'}, dict(board='Edexcel', table=[['31'], ['4'], ['9'], ['15'], ['2'], ['7'], ['1'], ['22'], ['6'], ['3'], ['18'], ['5'], ['2'], ['8'], ['11'], ['1'], ['4'], ['13'], ['2'], ['6']])),
 ("Simpson's Index", '', {"Simpson's Index, D": '0.909', 'Species richness': '20'}, dict(board='OCR', table=[['31'], ['4'], ['9'], ['15'], ['2'], ['7'], ['1'], ['22'], ['6'], ['3'], ['18'], ['5'], ['2'], ['8'], ['11'], ['1'], ['4'], ['13'], ['2'], ['6']])),
 ('Index of Diversity', 'Formula=D=1', {'Index of diversity': '0.643'}, dict(board='Edexcel', table=[['24'], ['11'], ['0'], ['7'], ['3'], ['1']])),
 ("Simpson's Index", 'Formula=D=N', {"Simpson's Index, D": '2.92'}, dict(board='OCR', table=[['24'], ['11'], ['0'], ['7'], ['3'], ['1']], bad=[['6.5'], ['3']])),
 ('Index of Diversity', 'The question gives=N and; All organisms, N=46; Sn(n-1)=710', {'Index of diversity': '2.92'}, dict(board='Edexcel', miss='The question gives=N and; All organisms, N=46', bad='The question gives=N and; All organisms, N=6; Sn(n-1)=710')),
 ("Simpson's Index", 'Formula=D=N; The question gives=N and; All organisms, N=46; Sn(n-1)=710', {"Simpson's Index, D": '2.92'}, dict(board='OCR')),
 ("Simpson's Index", '', {"Simpson's Index, D": '0.617', 'Species richness': '3'}, dict(board='OCR', table=[['2.5'], ['1.5'], ['4.0']], work=['Evenness'])),
 ('Heterozygosity Index', 'Heterozygotes=37; Individuals in all=148', {'Heterozygosity index': '0.250'}, dict(board='Edexcel', zero='Individuals in all', miss='Heterozygotes=37', bad='Heterozygotes=150; Individuals in all=148')),
 ('Heterozygosity Index', 'Heterozygotes=9; Individuals in all=30', {'Heterozygosity index': '0.300'}, dict(board='Edexcel')),
 ('Heterozygosity Index', 'Heterozygotes=0; Individuals in all=30', {'Heterozygosity index': '0'}, dict(board='Edexcel', bad='Heterozygotes=-3; Individuals in all=30')),
 ('Heterozygosity Index', 'Heterozygosity index=0.320; Individuals in all=50', {'Heterozygotes': '16'}, dict(board='Edexcel', unit='Heterozygosity index=32.0 %; Individuals in all=50', bad='Heterozygosity index=1.2; Individuals in all=50')),
 ('Heterozygosity Index', 'Heterozygosity index=0.150; Heterozygotes=12', {'Individuals in all': '80'}, dict(board='Edexcel')),
 ('Genetic Diversity', 'Polymorphic gene loci=37; All gene loci=148', {'Genetic diversity': '0.250'}, dict(board='OCR', zero='All gene loci', miss='Polymorphic gene loci=37', bad='Polymorphic gene loci=150; All gene loci=148')),
 ('Genetic Diversity', 'Polymorphic gene loci=9; All gene loci=30', {'Genetic diversity': '0.300'}, dict(board='OCR')),
 ('Genetic Diversity', 'Polymorphic gene loci=0; All gene loci=30', {'Genetic diversity': '0'}, dict(board='OCR', bad='Polymorphic gene loci=-3; All gene loci=30')),
 ('Genetic Diversity', 'Genetic diversity=0.320; All gene loci=50', {'Polymorphic gene loci': '16'}, dict(board='OCR', unit='Genetic diversity=32.0 %; All gene loci=50', bad='Genetic diversity=1.2; All gene loci=50')),
 ('Genetic Diversity', 'Genetic diversity=0.150; Polymorphic gene loci=12', {'All gene loci': '80'}, dict(board='OCR')),
 ('Mean and SD', '', {'Mean': '12.84', 'Standard deviation': '0.820', 'Median': '12.90', 'Range': '2.200'}, dict(board=['Edexcel', 'OCR'], table=[['12.4'], ['13.1'], ['11.8'], ['12.9'], ['14.0']], miss=[['3']], bad=[], work=['68 %'])),
 ('Mean and SD', '', {'Mean': '24.1', 'Standard deviation': '3.35', 'Median': '24.0', 'Range': '13.0'}, dict(board=['Edexcel', 'OCR'], table=[['21'], ['25'], ['19'], ['30'], ['22'], ['27'], ['24'], ['24'], ['26'], ['20'], ['23'], ['28'], ['18'], ['25'], ['29'], ['22'], ['21'], ['24'], ['26'], ['23'], ['27'], ['25'], ['20'], ['22'], ['24'], ['31']])),
 ('Mean and SD', 'Frequencies=in', {'Mean': '2.20', 'Standard deviation': '0.834', 'Median': '2.00', 'Range': '3.00'}, dict(board=['Edexcel', 'OCR'], table=[['1', '4'], ['2', '9'], ['3', '6'], ['4', '1']], bad=[['1', '4'], ['2', '-9']])),
 ('Mean and SD', '', {'Mean': '0.750', 'Standard deviation': '2.72'}, dict(board=['Edexcel', 'OCR'], table=[['-2.5'], ['0'], ['1.5'], ['4.0']])),
 ('Mean and SD', '', {'Mean': '7.20', 'Standard deviation': '0'}, dict(board=['Edexcel', 'OCR'], table=[['7.2'], ['7.2'], ['7.2']])),
 ('Do SD Bars Overlap?', 'Mean of A=14.2; SD or 2 SD of A=1.1; Mean of B=17.0; SD or 2 SD of B=1.3', {'The bars': 'do not overlap'}, dict(board='Edexcel', miss='Mean of A=14.2', bad='Mean of A=14.2; SD or 2 SD of A=-1.1; Mean of B=17.0; SD or 2 SD of B=1.3', work=['there is a significant difference'])),
 ('Do SD Bars Overlap?', 'The question gives=1 SD, bars of 2; Mean of A=14.2; SD or 2 SD of A=1.1; Mean of B=17.0; SD or 2 SD of B=1.3', {'The bars': 'overlap'}, dict(board='Edexcel', work=['there is no significant difference'])),
 ('Do SD Bars Overlap?', 'The question gives=2 SD; Mean of A=50; SD or 2 SD of A=6; Mean of B=41; SD or 2 SD of B=2', {'The bars': 'do not overlap'}, dict(board='Edexcel')),
 ('Do SD Bars Overlap?', 'Mean of A=0; SD or 2 SD of A=3; Mean of B=5; SD or 2 SD of B=2', {'The bars': 'overlap'}, dict(board='Edexcel')),
 ('Do SD Bars Overlap?', 'Mean of A=-4; SD or 2 SD of A=0.5; Mean of B=-6; SD or 2 SD of B=0.5', {'The bars': 'do not overlap'}, dict(board='Edexcel', miss='The question gives=(choose); Mean of A=-4; SD or 2 SD of A=0.5; Mean of B=-6; SD or 2 SD of B=0.5')),
 ('Trophic Efficiency', 'Values are=biomass; Biomass intake=850; Biomass transferred=92', {'Efficiency': '10.8 %'}, dict(board='Edexcel', unit='Values are=biomass; Biomass intake=0.850 kg; Biomass transferred=0.0920 kg', zero='Biomass intake', miss='Values are=biomass; Biomass intake=850', bad='Values are=biomass; Biomass intake=850; Biomass transferred=-92')),
 ('Trophic Efficiency', 'Values are=biomass; Biomass intake=2.40 tonnes; Biomass lost=2.10 tonnes', {'Biomass transferred': '3.0x105 g', 'Efficiency': '12.5 %'}, dict(board='Edexcel')),
 ('Trophic Efficiency', 'Values are=biomass; Efficiency=11.0; Biomass transferred=3.30', {'Biomass intake': '30.0 g'}, dict(board='Edexcel')),
 ('Trophic Efficiency', 'Values are=biomass; Efficiency=8.00; Biomass intake=1250', {'Biomass transferred': '100 g'}, dict(board='Edexcel', bad='Values are=biomass; Efficiency=108; Biomass intake=1250')),
 ('Trophic Efficiency', 'Values are=biomass; Biomass intake=? tonnes; Biomass lost=2.10 tonnes; Efficiency=8.00', {'Biomass intake': '2.28 tonnes', 'Biomass transferred': '1.83x105 g'}, dict(board='Edexcel')),
 ('Trophic Efficiency', 'Energy lost=7.40; Efficiency=12.0', {'Energy available': '8.41 kJ', 'Energy transferred': '1.01 kJ'}, dict(board='Edexcel')),
 ('Trophic Efficiency', 'Energy available=21000; Energy transferred=1870', {'Efficiency': '8.90 %'}, dict(board='Edexcel', unit='Energy available=21.0 MJ; Energy transferred=1.87 MJ')),
 ('Trophic Efficiency', 'Energy available=4500; Energy lost=4050', {'Energy transferred': '450 kJ', 'Efficiency': '10.0 %'}, dict(board='Edexcel')),
 ('Transfer Efficiency', 'Biomass intake=850; Biomass transferred=92', {'Efficiency': '10.8 %'}, dict(board='OCR', unit='Biomass intake=0.850 kg; Biomass transferred=0.0920 kg', zero='Biomass intake', miss='Biomass intake=850', bad='Biomass intake=850; Biomass transferred=-92')),
 ('Transfer Efficiency', 'Biomass intake=2.40 tonnes; Biomass lost=2.10 tonnes', {'Biomass transferred': '3.0x105 g', 'Efficiency': '12.5 %'}, dict(board='OCR')),
 ('Transfer Efficiency', 'Efficiency=11.0; Biomass transferred=3.30', {'Biomass intake': '30.0 g'}, dict(board='OCR')),
 ('Transfer Efficiency', 'Efficiency=8.00; Biomass intake=1250', {'Biomass transferred': '100 g'}, dict(board='OCR', bad='Efficiency=108; Biomass intake=1250')),
 ('Transfer Efficiency', 'Biomass intake=? tonnes; Biomass lost=2.10 tonnes; Efficiency=8.00', {'Biomass intake': '2.28 tonnes', 'Biomass transferred': '1.83x105 g'}, dict(board='OCR')),
 ('Transfer Efficiency', 'Values are=energy; Energy lost=7.40; Efficiency=12.0', {'Energy available': '8.41 kJ', 'Energy transferred': '1.01 kJ'}, dict(board='OCR')),
 ('Transfer Efficiency', 'Values are=energy; Energy available=21000; Energy transferred=1870', {'Efficiency': '8.90 %'}, dict(board='OCR', unit='Values are=energy; Energy available=21.0 MJ; Energy transferred=1.87 MJ')),
 ('Transfer Efficiency', 'Values are=energy; Energy available=4500; Energy lost=4050', {'Energy transferred': '450 kJ', 'Efficiency': '10.0 %'}, dict(board='OCR')),
 ('Respiratory Quotient', 'CO2 produced=5.6; O2 consumed=8.0', {'RQ': '0.70'}, dict(board=['Edexcel', 'OCR'], zero='O2 consumed', miss='CO2 produced=5.6', bad='CO2 produced=5.6; O2 consumed=-8', work=['CO2 produced'])),
 ('Respiratory Quotient', 'RQ=0.92; O2 consumed=25.0', {'CO2 produced': '23'}, dict(board=['Edexcel', 'OCR'])),
 ('Respiratory Quotient', 'RQ=1.0; CO2 produced=13.5', {'O2 consumed': '14'}, dict(board=['Edexcel', 'OCR'])),
 ('Respiratory Quotient', 'CO2 produced=51; O2 consumed=72.5', {'RQ': '0.703'}, dict(board=['Edexcel', 'OCR'])),
 ('Respiratory Quotient', 'CO2 produced=0; O2 consumed=8.0', {'RQ': '0'}, dict(board=['Edexcel', 'OCR'])),
 ('Lincoln Index', 'First sample=84; Second sample=70; Marked in it=21', {'Population size': '280'}, dict(board='Edexcel', zero='Marked in it', miss='First sample=84; Second sample=70', bad='First sample=84; Second sample=70; Marked in it=71', work=['S1'])),
 ('Lincoln Index', 'First sample=45; Second sample=52; Marked in it=9', {'Population size': '260'}, dict(board='Edexcel')),
 ('Lincoln Index', 'Population size=600; Second sample=80; Marked in it=16', {'First sample, S1': '120'}, dict(board='Edexcel')),
 ('Lincoln Index', 'Population size=600; First sample=90; Marked in it=12', {'Second sample, S2': '80'}, dict(board='Edexcel', bad='First sample=84; Second sample=70; Marked in it=-2')),
 ('Lincoln Index', 'Population size=1500; First sample=100; Second sample=75', {'Marked in it, R': '5'}, dict(board='Edexcel')),
 ('Population Growth', 'Number at the start=250; Time for=30; Time=6', {'Number of divisions': '12', 'Number at the end': '1024000'}, dict(board=['Edexcel', 'OCR'], unit='Number at the start=250; Time for=0.5 h; Time=360 min', zero='Time for', miss='Number at the start=250', bad='Number at the start=-250; Time for=30; Time=6', work=['N0'])),
 ('Population Growth', 'Number at the start=5; Number of divisions=8', {'Number at the end': '1280'}, dict(board=['Edexcel', 'OCR'], bad='Number at the start=5; Number of divisions=8.5')),
 ('Population Growth', 'Number at the end=76800; Number of divisions=10', {'Number at the start': '75'}, dict(board=['Edexcel', 'OCR'])),
 ('Population Growth', 'Number at the start=1; Number at the end=1e6', {'Number of divisions': '20', 'Whole ones, at least': '20'}, dict(board=['Edexcel', 'OCR'])),
 ('Population Growth', 'Number at the start=20; Time for=40; 1st division=60; Time=3', {'Number of divisions': '4', 'Number at the end': '320'}, dict(board=['Edexcel', 'OCR'])),
 ('Population Growth', 'Number at the start=1; Time for=6 h; Time=2 days; Volume of them=1.28e-3 mm3', {'Number at the end': '256', 'Mean volume of one': '5.00x10-6 mm3'}, dict(board=['Edexcel', 'OCR'])),
 ('Growth Rate Constant', 'Number at the start=1000; Number at the end=64000; Time between=2', {'Growth rate constant': '3.00 h-1', 'Generation time': '0.333 h'}, dict(board='Edexcel', unit='Time counted in=hours; Number at the start=1.00e3; Number at the end=6.40e4; Time between=2.00', zero='Time between', miss='Number at the start=1000; Number at the end=64000', bad='Number at the start=-1000; Number at the end=64000; Time between=2', work=['log'])),
 ('Growth Rate Constant', 'Values are=already; log10 at the start=3.0; log10 at the end=4.806; Time between=2', {'Growth rate constant': '3.0 h-1'}, dict(board='Edexcel', miss='Values are=already; log10 at the start=3.0; Time between=2')),
 ('Growth Rate Constant', 'Number at the start=0.045; Number at the end=0.620; Time counted in=minutes; Time between=150', {'Growth rate constant': '0.025 min-1', 'Generation time': '40 min'}, dict(board='Edexcel')),
 ('Growth Rate Constant', 'Growth rate constant=1.50; Number at the start=2.00e4; Time between=6.00', {'Number at the end': '1.02x107'}, dict(board='Edexcel')),
 ('Growth Rate Constant', 'Growth rate constant=1.50; Number at the end=5.00e5; Time between=6.00', {'Number at the start': '977'}, dict(board='Edexcel')),
 ('Growth Rate Constant', 'Growth rate constant=0.800; Number at the start=300; Number at the end=9600', {'Time between': '6.25 h'}, dict(board='Edexcel')),
 ('Growth Rate Constant', 'Time counted in=minutes; Generation time=20.0; Number at the start=500; Time between=180', {'Growth rate constant': '0.0500 min-1', 'Number at the end': '2.56x105'}, dict(board='Edexcel')),
 ('Growth Rate Constant', 'Generation time=0.500', {'Growth rate constant': '2.00 h-1'}, dict(board='Edexcel')),
 ('Growth Rate Constant', 'Growth rate constant=0.0400; Time counted in=minutes', {'Generation time': '25.0 min'}, dict(board='Edexcel')),
 ('Growth Rate Constant', 'Number at the start=8000; Number at the end=1000; Time between=5.00', {'Growth rate constant': '-0.600 h-1'}, dict(board='Edexcel', work=['there is no generation time'])),
 ('Growth Rate Constant', 'Number at the start=120; Number at the end=1900; Time counted in=days; Time between=9.0', {'Growth rate constant': '0.44 day-1', 'Generation time': '2.3 days'}, dict(board='Edexcel')),
 ('Growth Rate Constant', 'Number at the start=120; Number at the end=1900; Time counted in=weeks; Time between=3.0', {'Growth rate constant': '1.3 week-1', 'Generation time': '0.75 weeks'}, dict(board='Edexcel')),
 ('Growth Rate Constant', 'Number at the start=120; Number at the end=1900; Time counted in=years; Time between=12', {'Growth rate constant': '0.332 year-1', 'Generation time': '3.01 years'}, dict(board='Edexcel')),
 ('Percentage', 'Part=17; Whole=425', {'Percentage': '4 %', 'which is 1 in': '25.0'}, dict(board='Edexcel', zero='Whole', miss='Part=17', bad='Part=-17; Whole=425')),
 ('Percentage', 'Part=0; Whole=425', {'Percentage': '0 %'}, dict(board='Edexcel')),
 ('Percentage', 'Whole=60; Percentage=15', {'Part': '9.000', 'which is 1 in': '6.67'}, dict(board='Edexcel', unit='Whole=60; Percentage=0.15 (0 to 1)')),
 ('Percentage', 'Part=3.20; Percentage=80.0', {'Whole': '4.00'}, dict(board='Edexcel')),
 ('Percentage', 'Part=9; Whole=45', {'Percentage': '20 %', 'which is 1 in': '5.00'}, dict(board='Edexcel')),
 ('Percentage Error', 'Uncertainty each=0.5; Number of readings=2; Value measured=12.5', {'Percentage error': '8.0 %'}, dict(board=['Edexcel', 'OCR'], zero='Value measured', miss='Uncertainty each=0.5', bad='Uncertainty each=-0.5; Value measured=12.5')),
 ('Percentage Error', 'Uncertainty each=0.01; Value measured=0.84', {'Percentage error': '1.2 %'}, dict(board=['Edexcel', 'OCR'])),
 ('Percentage Error', 'Percentage error=2.0; Uncertainty each=0.05; Number of readings=2', {'Value measured': '5.0'}, dict(board=['Edexcel', 'OCR'])),
 ('Percentage Error', 'Percentage error=4.0; Value measured=25', {'Uncertainty each time': '1.0'}, dict(board=['Edexcel', 'OCR'])),
 ('Percentage Error', 'Uncertainty each=1; Value measured=48', {'Percentage error': '2.08 %'}, dict(board=['Edexcel', 'OCR'])),
 ('Histogram: Density', 'Class: from=10; Class: to=25; Frequency=18', {'Class width': '15', 'Frequency density': '1.20'}, dict(board=['Edexcel', 'OCR'], zero='Class: to=10; Class: from=10; Frequency=18', miss='Frequency=18', bad='Class: from=25; Class: to=10; Frequency=18')),
 ('Histogram: Density', 'Class width=0.5; Frequency=7', {'Frequency density': '14'}, dict(board=['Edexcel', 'OCR'])),
 ('Histogram: Density', 'Class width=20; Frequency density=1.35', {'Frequency': '27.00'}, dict(board=['Edexcel', 'OCR'])),
 ('Histogram: Density', 'Frequency density=0.80; Frequency=12', {'Class width': '15'}, dict(board=['Edexcel', 'OCR'])),
 ('Histogram: Density', 'Class: from=-5; Class: to=5; Frequency=0', {'Frequency density': '0'}, dict(board=['Edexcel', 'OCR'])),
 ('Genetic Cross', 'Alleles=neither', {'Phenotype ratio': '1 : 2 : 1'}, dict(board='Edexcel')),
 ('Genetic Cross', 'Parent 2, gene A=aa; Alleles=neither', {'Phenotype ratio': '1 : 1'}, dict(board='Edexcel')),
 ('Linked Genes', 'Parent 2=AB and ab', {'Phenotype ratio': '3 : 1', 'Phenotype A-B-': '75.0 %', 'Phenotype aabb': '25.0 %'}, dict(board=['Edexcel', 'OCR'], bad='Recombinants, %=60', miss='Recombinants counted=18', zero='Recombinants counted=0; All the offspring=0')),
 ('Linked Genes', 'Parent 2=ab and ab', {'Phenotype ratio': '1 : 1', 'Phenotype A-B-': '50.0 %', 'Phenotype aabb': '50.0 %'}, dict(board=['Edexcel', 'OCR'])),
 ('Linked Genes', 'Parent 2=ab and ab; Recombinants counted=36; All the offspring=240', {'Recombinants, %': '15 %', 'Phenotype A-B-': '42.5 %', 'Phenotype A-bb': '7.50 %', 'Phenotype aaB-': '7.50 %', 'Phenotype aabb': '42.5 %'}, dict(board=['Edexcel', 'OCR'], bad='Recombinants counted=200; All the offspring=240')),
 ('Linked Genes', 'Parent 1=Ab and aB; Parent 2=Ab and aB', {'Phenotype ratio': '2 : 1 : 1', 'Phenotype A-B-': '50.0 %', 'Phenotype A-bb': '25.0 %', 'Phenotype aaB-': '25.0 %'}, dict(board=['Edexcel', 'OCR'])),
 ('Linked Genes', 'Parent 2=AB and ab; Recombinants, %=20', {'Phenotype A-B-': '66.0 %', 'Phenotype A-bb': '9.00 %', 'Phenotype aaB-': '9.00 %', 'Phenotype aabb': '16.0 %'}, dict(board=['Edexcel', 'OCR'], unit='Parent 2=AB and ab; Recombinants, %=0.20 (0 to 1)')),
 ('Linked Genes', 'Parent 1=Ab and aB; Parent 2=ab and ab; Recombinants, %=8', {'Phenotype A-B-': '4.00 %', 'Phenotype A-bb': '46.0 %', 'Phenotype aaB-': '46.0 %', 'Phenotype aabb': '4.00 %'}, dict(board=['Edexcel', 'OCR'])),
 ('Linked Genes', 'Parent 1=AB and AB; Parent 2=AB and ab', {'Phenotype ratio': '1'}, dict(board=['Edexcel', 'OCR'])),
 ('Linked Genes', 'Parent 1=ab and ab; Parent 2=AB and AB', {'Phenotype ratio': '1'}, dict(board=['Edexcel', 'OCR'])),
 ('Linked Genes', 'Parent 1=AB and Ab; Parent 2=AB and ab', {'Phenotype ratio': '3 : 1'}, dict(board=['Edexcel', 'OCR'])),
 ('Linked Genes', 'Parent 1=ab and ab; Parent 2=AB and Ab', {'Phenotype ratio': '1 : 1'}, dict(board=['Edexcel', 'OCR'])),
 ('Linked Genes', 'Parent 1=AB and aB; Parent 2=AB and ab', {'Phenotype ratio': '3 : 1'}, dict(board=['Edexcel', 'OCR'])),
 ('Linked Genes', 'Parent 1=ab and ab; Parent 2=AB and aB', {'Phenotype ratio': '1 : 1'}, dict(board=['Edexcel', 'OCR'])),
 ('Linked Genes', 'Parent 1=Ab and Ab; Parent 2=AB and ab', {'Phenotype ratio': '1 : 1'}, dict(board=['Edexcel', 'OCR'])),
 ('Linked Genes', 'Parent 1=ab and ab; Parent 2=Ab and Ab', {'Phenotype ratio': '1'}, dict(board=['Edexcel', 'OCR'])),
 ('Linked Genes', 'Parent 1=Ab and ab; Parent 2=AB and ab', {'Phenotype ratio': '2 : 1 : 1'}, dict(board=['Edexcel', 'OCR'])),
 ('Linked Genes', 'Parent 1=ab and ab; Parent 2=Ab and ab', {'Phenotype ratio': '1 : 1'}, dict(board=['Edexcel', 'OCR'])),
 ('Linked Genes', 'Parent 1=aB and aB; Parent 2=AB and ab', {'Phenotype ratio': '1 : 1'}, dict(board=['Edexcel', 'OCR'])),
 ('Linked Genes', 'Parent 1=ab and ab; Parent 2=aB and aB', {'Phenotype ratio': '1'}, dict(board=['Edexcel', 'OCR'])),
 ('Linked Genes', 'Parent 1=aB and ab; Parent 2=AB and ab', {'Phenotype ratio': '2 : 1 : 1'}, dict(board=['Edexcel', 'OCR'])),
 ('Linked Genes', 'Parent 1=ab and ab; Parent 2=aB and ab', {'Phenotype ratio': '1 : 1'}, dict(board=['Edexcel', 'OCR'])),
 ('Osmosis: % Change', 'Concentrations in=mol', {'% change at 0.1': '12 %', '% change at 0.3': '2.9 %', '% change at 0.5': '-7.8 %', 'No change at': '0.35 mol dm-3'}, dict(board=['Edexcel', 'OCR'], table=[['0.1', '5.00', '5.60'], ['0.3', '5.20', '5.35'], ['0.5', '5.10', '4.70']], miss=[['0.1', '5.0', '']], bad=[['0.1', '5.0', '-4']], zero=[['0.1', '0', '4']], work=['No change: the solution'])),
 ('Osmosis: % Change', 'Concentrations in=g dm', {'% change at 50': '7.50 %', '% change at 150': '-6.25 %', 'No change at': '105 g dm-3'}, dict(board=['Edexcel', 'OCR'], table=[['50', '40.0', '43.0'], ['150', '40.0', '37.5']])),
 ('Osmosis: % Change', 'Concentrations in=%', {'No change at': '3.60 %'}, dict(board=['Edexcel', 'OCR'], table=[['2', '30.0', '31.0'], ['6', '30.0', '28.5']])),
 ('Osmosis: % Change', 'Concentrations in=cells', {'% change at 1': '3.33 %'}, dict(board=['Edexcel', 'OCR'], table=[['1', '30.0', '31.0']])),
 ('Osmosis: % Change', 'Concentrations in=units', {'% change': '3.33 %'}, dict(board=['Edexcel', 'OCR'], table=[['', '30.0', '31.0']])),
 ("Spearman's Rank", '', {'rs': '0.8571', 'Number of pairs': '7', 'Critical value': '0.7857', 'Correlation': 'positive', 'Result': 'significant', 'Null hypothesis': 'reject'}, dict(board=['Edexcel', 'OCR'], table=[['3.1', '12'], ['4.7', '15'], ['2.2', '14'], ['6.8', '21'], ['5.5', '19'], ['7.9', '18'], ['1.4', '9']], miss=[['1', '2'], ['3', '']], bad=[['1', '1'], ['1', '2'], ['1', '3'], ['1', '4'], ['1', '5']], zero=[['1', '3'], ['2', '4']], work=['the highest 1'])),
 ("Spearman's Rank", '', {'rs': '-0.9455', 'Number of pairs': '10', 'Critical value': '0.6485', 'Correlation': 'negative', 'Result': 'significant', 'Null hypothesis': 'reject'}, dict(board=['Edexcel', 'OCR'], table=[['5', '40'], ['8', '38'], ['8', '35'], ['11', '35'], ['14', '30'], ['14', '31'], ['17', '26'], ['20', '28'], ['23', '20'], ['26', '22']])),
 ("Spearman's Rank", '', {'rs': '0.7682', 'Number of pairs': '26', 'Critical value': '0.3901', 'Correlation': 'positive', 'Result': 'significant', 'Null hypothesis': 'reject'}, dict(board=['Edexcel', 'OCR'], table=[['1', '4'], ['2', '1'], ['3', '9'], ['4', '2'], ['5', '14'], ['6', '7'], ['7', '3'], ['8', '18'], ['9', '6'], ['10', '11'], ['11', '5'], ['12', '20'], ['13', '8'], ['14', '13'], ['15', '24'], ['16', '10'], ['17', '16'], ['18', '12'], ['19', '26'], ['20', '15'], ['21', '21'], ['22', '17'], ['23', '23'], ['24', '19'], ['25', '25'], ['26', '22']])),
 ("Spearman's Rank", '', {'rs': '-0.1579', 'Number of pairs': '20', 'Critical value': '0.4466', 'Correlation': 'negative', 'Result': 'not significant', 'Null hypothesis': 'accept'}, dict(board=['Edexcel', 'OCR'], table=[['1', '15'], ['2', '9'], ['3', '17'], ['4', '12'], ['5', '3'], ['6', '20'], ['7', '6'], ['8', '11'], ['9', '1'], ['10', '14'], ['11', '8'], ['12', '19'], ['13', '5'], ['14', '10'], ['15', '18'], ['16', '2'], ['17', '13'], ['18', '7'], ['19', '16'], ['20', '4']])),
 ("Spearman's Rank", 'Significance level=0.1', {'rs': '-0.1579', 'Number of pairs': '20', 'Critical value': '0.3805', 'Correlation': 'negative', 'Result': 'not significant', 'Null hypothesis': 'accept'}, dict(board='Edexcel', table=[['1', '15'], ['2', '9'], ['3', '17'], ['4', '12'], ['5', '3'], ['6', '20'], ['7', '6'], ['8', '11'], ['9', '1'], ['10', '14'], ['11', '8'], ['12', '19'], ['13', '5'], ['14', '10'], ['15', '18'], ['16', '2'], ['17', '13'], ['18', '7'], ['19', '16'], ['20', '4']])),
 ("Spearman's Rank", 'Significance level=0.01', {'rs': '-0.9455', 'Number of pairs': '10', 'Critical value': '0.7939', 'Correlation': 'negative', 'Result': 'significant', 'Null hypothesis': 'reject'}, dict(board='Edexcel', table=[['5', '40'], ['8', '38'], ['8', '35'], ['11', '35'], ['14', '30'], ['14', '31'], ['17', '26'], ['20', '28'], ['23', '20'], ['26', '22']])),
 ("Spearman's Rank", 'Significance level=10 % (', {'rs': '-0.9455', 'Number of pairs': '10', 'Critical value': '0.5636', 'Correlation': 'negative', 'Result': 'significant', 'Null hypothesis': 'reject'}, dict(board='OCR', table=[['5', '40'], ['8', '38'], ['8', '35'], ['11', '35'], ['14', '30'], ['14', '31'], ['17', '26'], ['20', '28'], ['23', '20'], ['26', '22']])),
 ("Spearman's Rank", 'Significance level=2 % (', {'rs': '-0.9455', 'Number of pairs': '10', 'Critical value': '0.7455', 'Correlation': 'negative', 'Result': 'significant', 'Null hypothesis': 'reject'}, dict(board='OCR', table=[['5', '40'], ['8', '38'], ['8', '35'], ['11', '35'], ['14', '30'], ['14', '31'], ['17', '26'], ['20', '28'], ['23', '20'], ['26', '22']])),
 ("Spearman's Rank", 'Significance level=1 % (', {'rs': '-0.9455', 'Number of pairs': '10', 'Critical value': '0.7939', 'Correlation': 'negative', 'Result': 'significant', 'Null hypothesis': 'reject'}, dict(board='OCR', table=[['5', '40'], ['8', '38'], ['8', '35'], ['11', '35'], ['14', '30'], ['14', '31'], ['17', '26'], ['20', '28'], ['23', '20'], ['26', '22']])),
 ("Spearman's Rank", 'Significance level=10 % (', {'rs': '1.000', 'Number of pairs': '4', 'Critical value': '1.000', 'Correlation': 'positive', 'Result': 'significant', 'Null hypothesis': 'reject'}, dict(board='OCR', table=[['1', '2'], ['2', '3'], ['3', '5'], ['4', '9']], bad=[['1', '1'], ['2', '2'], ['3', '3']])),
 ("Spearman's Rank", 'Critical value given=0.82; Significance level=0.01', {'rs': '0.8571', 'Number of pairs': '7', 'Critical value': '0.82', 'Correlation': 'positive', 'Result': 'significant', 'Null hypothesis': 'reject'}, dict(board='Edexcel', table=[['3.1', '12'], ['4.7', '15'], ['2.2', '14'], ['6.8', '21'], ['5.5', '19'], ['7.9', '18'], ['1.4', '9']])),
 ('t-Test, Unpaired', '', {'t': '6.201', 'Degrees of freedom': '9', 'Critical value': '2.262', 'P': '1.59x10-4', 'Result': 'significant', 'Null hypothesis': 'reject'}, dict(board=['Edexcel', 'OCR'], table=[['14.1', '11.0'], ['15.3', '12.2'], ['13.8', '11.9'], ['16.0', '10.7'], ['14.9', '12.8'], ['15.5', '']], miss=[['14.1', '11.0'], ['15.3', '']], bad=[['1', '2'], ['1', '2'], ['1', '2']], zero=[['14.1', '']])),
 ('t-Test, Unpaired', '', {'t': '0.2928', 'Degrees of freedom': '10', 'Critical value': '2.228', 'P': '0.776', 'Result': 'not significant', 'Null hypothesis': 'accept'}, dict(board=['Edexcel', 'OCR'], table=[['23', '24'], ['27', '29'], ['25', '21'], ['30', '28'], ['22', '25'], ['26', '23']])),
 ('t-Test, Unpaired', '', {'t': '3.019', 'Degrees of freedom': '50', 'Critical value': '2.009', 'P': '0.00399', 'Result': 'significant', 'Null hypothesis': 'reject'}, dict(board=['Edexcel', 'OCR'], table=[['5', '7'], ['12', '12'], ['8', '17'], ['15', '9'], ['11', '14'], ['7', '19'], ['14', '11'], ['10', '16'], ['6', '8'], ['13', '13'], ['9', '18'], ['5', '10'], ['12', '15'], ['8', '7'], ['15', '12'], ['11', '17'], ['7', '9'], ['14', '14'], ['10', '19'], ['6', '11'], ['13', '16'], ['9', '8'], ['5', '13'], ['12', '18'], ['8', '10'], ['15', '15']])),
 ('t-Test, Unpaired', 'Significance level=0.1', {'t': '3.019', 'Degrees of freedom': '50', 'Critical value': '1.676', 'P': '0.00399', 'Result': 'significant', 'Null hypothesis': 'reject'}, dict(board='Edexcel', table=[['5', '7'], ['12', '12'], ['8', '17'], ['15', '9'], ['11', '14'], ['7', '19'], ['14', '11'], ['10', '16'], ['6', '8'], ['13', '13'], ['9', '18'], ['5', '10'], ['12', '15'], ['8', '7'], ['15', '12'], ['11', '17'], ['7', '9'], ['14', '14'], ['10', '19'], ['6', '11'], ['13', '16'], ['9', '8'], ['5', '13'], ['12', '18'], ['8', '10'], ['15', '15']])),
 ('t-Test, Unpaired', 'Significance level=0.01', {'t': '6.201', 'Degrees of freedom': '9', 'Critical value': '3.250', 'P': '1.59x10-4', 'Result': 'significant', 'Null hypothesis': 'reject'}, dict(board='Edexcel', table=[['14.1', '11.0'], ['15.3', '12.2'], ['13.8', '11.9'], ['16.0', '10.7'], ['14.9', '12.8'], ['15.5', '']])),
 ('t-Test, Unpaired', 'Significance level=10 % (', {'t': '0.2928', 'Degrees of freedom': '10', 'Critical value': '1.812', 'P': '0.776', 'Result': 'not significant', 'Null hypothesis': 'accept'}, dict(board='OCR', table=[['23', '24'], ['27', '29'], ['25', '21'], ['30', '28'], ['22', '25'], ['26', '23']])),
 ('t-Test, Unpaired', 'Significance level=2 % (', {'t': '6.201', 'Degrees of freedom': '9', 'Critical value': '2.821', 'P': '1.59x10-4', 'Result': 'significant', 'Null hypothesis': 'reject'}, dict(board='OCR', table=[['14.1', '11.0'], ['15.3', '12.2'], ['13.8', '11.9'], ['16.0', '10.7'], ['14.9', '12.8'], ['15.5', '']])),
 ('t-Test, Unpaired', 'Significance level=1 % (', {'t': '6.201', 'Degrees of freedom': '9', 'Critical value': '3.250', 'P': '1.59x10-4', 'Result': 'significant', 'Null hypothesis': 'reject'}, dict(board='OCR', table=[['14.1', '11.0'], ['15.3', '12.2'], ['13.8', '11.9'], ['16.0', '10.7'], ['14.9', '12.8'], ['15.5', '']])),
 ('t-Test, Unpaired', 'Data=means; Mean 1=48.2; SD 1=5.1; Number in 1=12; Mean 2=43.9; SD 2=4.4; Number in 2=10', {'t': '2.123', 'Degrees of freedom': '20', 'Critical value': '2.086', 'P': '0.0465', 'Result': 'significant', 'Null hypothesis': 'reject'}, dict(board='Edexcel', miss='Data=means; Mean 1=48.2; SD 1=5.1; Number in 1=12', bad='Data=means; Mean 1=48.2; SD 1=-5.1; Number in 1=12; Mean 2=43.9; SD 2=4.4; Number in 2=10', work=['the mean of group 1 is 4.3 greater'])),
 ('t-Test, Unpaired', 'Data=means; Mean A=48.2; SD A=5.1; Number in A=12; Mean B=43.9; SD B=4.4; Number in B=10', {'t': '2.123', 'Degrees of freedom': '20', 'Critical value': '2.086', 'P': '0.0465', 'Result': 'significant', 'Null hypothesis': 'reject'}, dict(board='OCR')),
 ('t-Test, Unpaired', 'Critical value given=2.26', {'t': '6.201', 'Degrees of freedom': '9', 'Critical value': '2.26', 'P': '1.59x10-4', 'Result': 'significant', 'Null hypothesis': 'reject'}, dict(board=['Edexcel', 'OCR'], table=[['14.1', '11.0'], ['15.3', '12.2'], ['13.8', '11.9'], ['16.0', '10.7'], ['14.9', '12.8'], ['15.5', '']])),
 ('t-Test, Paired', '', {'t': '3.071', 'Degrees of freedom': '6', 'Critical value': '2.447', 'P': '0.0219', 'Result': 'significant', 'Null hypothesis': 'reject'}, dict(board=['Edexcel', 'OCR'], table=[['72', '78'], ['68', '70'], ['75', '79'], ['80', '81'], ['66', '72'], ['71', '70'], ['77', '85']], miss=[['1', '2'], ['3', '']], bad=[['1', '2'], ['2', '3'], ['3', '4']], zero=[['1', '2']])),
 ('t-Test, Paired', '', {'t': '0', 'Degrees of freedom': '4', 'Critical value': '2.776', 'P': '1.00', 'Result': 'not significant', 'Null hypothesis': 'accept'}, dict(board=['Edexcel', 'OCR'], table=[['5.1', '5.0'], ['4.8', '5.2'], ['6.0', '5.8'], ['5.5', '5.6'], ['5.9', '5.7']])),
 ('t-Test, Paired', '', {'t': '2.342', 'Degrees of freedom': '25', 'Critical value': '2.060', 'P': '0.0274', 'Result': 'significant', 'Null hypothesis': 'reject'}, dict(board=['Edexcel', 'OCR'], table=[['60', '61'], ['67', '66'], ['63', '71'], ['70', '63'], ['66', '68'], ['62', '73'], ['69', '65'], ['65', '70'], ['61', '62'], ['68', '67'], ['64', '72'], ['60', '64'], ['67', '69'], ['63', '61'], ['70', '66'], ['66', '71'], ['62', '63'], ['69', '68'], ['65', '73'], ['61', '65'], ['68', '70'], ['64', '62'], ['60', '67'], ['67', '72'], ['63', '64'], ['70', '69']])),
 ('t-Test, Paired', 'Significance level=0.1', {'t': '2.342', 'Degrees of freedom': '25', 'Critical value': '1.708', 'P': '0.0274', 'Result': 'significant', 'Null hypothesis': 'reject'}, dict(board='Edexcel', table=[['60', '61'], ['67', '66'], ['63', '71'], ['70', '63'], ['66', '68'], ['62', '73'], ['69', '65'], ['65', '70'], ['61', '62'], ['68', '67'], ['64', '72'], ['60', '64'], ['67', '69'], ['63', '61'], ['70', '66'], ['66', '71'], ['62', '63'], ['69', '68'], ['65', '73'], ['61', '65'], ['68', '70'], ['64', '62'], ['60', '67'], ['67', '72'], ['63', '64'], ['70', '69']])),
 ('t-Test, Paired', 'Significance level=0.01', {'t': '3.071', 'Degrees of freedom': '6', 'Critical value': '3.707', 'P': '0.0219', 'Result': 'not significant', 'Null hypothesis': 'accept'}, dict(board='Edexcel', table=[['72', '78'], ['68', '70'], ['75', '79'], ['80', '81'], ['66', '72'], ['71', '70'], ['77', '85']])),
 ('t-Test, Paired', 'Significance level=10 % (', {'t': '3.071', 'Degrees of freedom': '6', 'Critical value': '1.943', 'P': '0.0219', 'Result': 'significant', 'Null hypothesis': 'reject'}, dict(board='OCR', table=[['72', '78'], ['68', '70'], ['75', '79'], ['80', '81'], ['66', '72'], ['71', '70'], ['77', '85']])),
 ('t-Test, Paired', 'Significance level=2 % (', {'t': '3.071', 'Degrees of freedom': '6', 'Critical value': '3.143', 'P': '0.0219', 'Result': 'not significant', 'Null hypothesis': 'accept'}, dict(board='OCR', table=[['72', '78'], ['68', '70'], ['75', '79'], ['80', '81'], ['66', '72'], ['71', '70'], ['77', '85']])),
 ('t-Test, Paired', 'Significance level=1 % (', {'t': '3.071', 'Degrees of freedom': '6', 'Critical value': '3.707', 'P': '0.0219', 'Result': 'not significant', 'Null hypothesis': 'accept'}, dict(board='OCR', table=[['72', '78'], ['68', '70'], ['75', '79'], ['80', '81'], ['66', '72'], ['71', '70'], ['77', '85']])),
 ('t-Test, Paired', 'Critical value given=2.4', {'t': '3.071', 'Degrees of freedom': '6', 'Critical value': '2.4', 'P': '0.0219', 'Result': 'significant', 'Null hypothesis': 'reject'}, dict(board=['Edexcel', 'OCR'], table=[['72', '78'], ['68', '70'], ['75', '79'], ['80', '81'], ['66', '72'], ['71', '70'], ['77', '85']])),
 ('Correlation, r', '', {'r': '0.8754', 'Degrees of freedom': '5', 'Critical value': '0.7545', 'P': '0.00983', 'Result': 'significant'}, dict(board='Edexcel', table=[['3.1', '12'], ['4.7', '15'], ['2.2', '14'], ['6.8', '21'], ['5.5', '19'], ['7.9', '18'], ['1.4', '9']], miss=[['1', '2'], ['3', '']], bad=[['1', '1'], ['1', '2'], ['1', '3']], zero=[['1', '2']])),
 ('Correlation, r', 'Significance level=0.1', {'r': '-0.1579', 'Critical value': '0.3783', 'Result': 'not significant'}, dict(board='Edexcel', table=[['1', '15'], ['2', '9'], ['3', '17'], ['4', '12'], ['5', '3'], ['6', '20'], ['7', '6'], ['8', '11'], ['9', '1'], ['10', '14'], ['11', '8'], ['12', '19'], ['13', '5'], ['14', '10'], ['15', '18'], ['16', '2'], ['17', '13'], ['18', '7'], ['19', '16'], ['20', '4']])),
 ('Correlation, r', 'Significance level=0.01', {'r': '0.7682', 'Critical value': '0.4958', 'Result': 'significant'}, dict(board='Edexcel', table=[['1', '4'], ['2', '1'], ['3', '9'], ['4', '2'], ['5', '14'], ['6', '7'], ['7', '3'], ['8', '18'], ['9', '6'], ['10', '11'], ['11', '5'], ['12', '20'], ['13', '8'], ['14', '13'], ['15', '24'], ['16', '10'], ['17', '16'], ['18', '12'], ['19', '26'], ['20', '15'], ['21', '21'], ['22', '17'], ['23', '23'], ['24', '19'], ['25', '25'], ['26', '22']])),
 ('Correlation, r', '', {'r': '-0.9608', 'Critical value': '0.6319', 'Result': 'significant'}, dict(board='Edexcel', table=[['5', '40'], ['8', '38'], ['8', '35'], ['11', '35'], ['14', '30'], ['14', '31'], ['17', '26'], ['20', '28'], ['23', '20'], ['26', '22']])),
 ('Correlation, r', 'Critical value given=0.75', {'r': '0.8754', 'Critical value': '0.75', 'Result': 'significant'}, dict(board='Edexcel', table=[['3.1', '12'], ['4.7', '15'], ['2.2', '14'], ['6.8', '21'], ['5.5', '19'], ['7.9', '18'], ['1.4', '9']])),
 ('Chi-Squared Test', '', {'Chi-squared': '1.500', 'Degrees of freedom': '1', 'Critical value': '3.841', 'P': '0.221', 'Result': 'not significant', 'Null hypothesis': 'accept'}, dict(board=['Edexcel', 'OCR'], table=[['102', '3'], ['26', '1']], miss=[['102', '3'], ['26', '']], bad=[['102.5', '3'], ['26', '1']], zero=[['0', '3'], ['0', '1']])),
 ('Chi-Squared Test', '', {'Chi-squared': '3.489', 'Degrees of freedom': '3', 'Critical value': '7.815', 'P': '0.322', 'Result': 'not significant', 'Null hypothesis': 'accept'}, dict(board=['Edexcel', 'OCR'], table=[['182', '9'], ['51', '3'], ['70', '3'], ['17', '1']])),
 ('Chi-Squared Test', 'Second column=none', {'Chi-squared': '9.310', 'Degrees of freedom': '3', 'Critical value': '7.815', 'P': '0.0254', 'Result': 'significant', 'Null hypothesis': 'reject'}, dict(board=['Edexcel', 'OCR'], table=[['30'], ['18'], ['27'], ['41']])),
 ('Chi-Squared Test', 'Second column=expected', {'Chi-squared': '4.200', 'Degrees of freedom': '2', 'Critical value': '5.991', 'P': '0.122', 'Result': 'not significant', 'Null hypothesis': 'accept'}, dict(board=['Edexcel', 'OCR'], table=[['48', '40'], ['30', '40'], ['42', '40']], bad=[['48', '40'], ['30', '40'], ['42', '60']], zero=[['48', '0'], ['30', '78']])),
 ('Chi-Squared Test', 'Significance level=0.1', {'Chi-squared': '1.500', 'Degrees of freedom': '1', 'Critical value': '2.706', 'P': '0.221', 'Result': 'not significant', 'Null hypothesis': 'accept'}, dict(board='Edexcel', table=[['102', '3'], ['26', '1']])),
 ('Chi-Squared Test', 'Second column=none; Significance level=0.01', {'Chi-squared': '9.310', 'Degrees of freedom': '3', 'Critical value': '11.34', 'P': '0.0254', 'Result': 'not significant', 'Null hypothesis': 'accept'}, dict(board='Edexcel', table=[['30'], ['18'], ['27'], ['41']])),
 ('Chi-Squared Test', 'Significance level=10 % (', {'Chi-squared': '3.489', 'Degrees of freedom': '3', 'Critical value': '6.251', 'P': '0.322', 'Result': 'not significant', 'Null hypothesis': 'accept'}, dict(board='OCR', table=[['182', '9'], ['51', '3'], ['70', '3'], ['17', '1']])),
 ('Chi-Squared Test', 'Significance level=2.5 % (', {'Chi-squared': '1.500', 'Degrees of freedom': '1', 'Critical value': '5.024', 'P': '0.221', 'Result': 'not significant', 'Null hypothesis': 'accept'}, dict(board='OCR', table=[['102', '3'], ['26', '1']])),
 ('Chi-Squared Test', 'Significance level=1 % (', {'Chi-squared': '3.489', 'Degrees of freedom': '3', 'Critical value': '11.34', 'P': '0.322', 'Result': 'not significant', 'Null hypothesis': 'accept'}, dict(board='OCR', table=[['182', '9'], ['51', '3'], ['70', '3'], ['17', '1']])),
 ('Chi-Squared Test', 'Significance level=0.5 % (', {'Chi-squared': '3.489', 'Degrees of freedom': '3', 'Critical value': '12.84', 'P': '0.322', 'Result': 'not significant', 'Null hypothesis': 'accept'}, dict(board='OCR', table=[['182', '9'], ['51', '3'], ['70', '3'], ['17', '1']])),
 ('Chi-Squared Test', 'Critical value given=7.82', {'Chi-squared': '3.489', 'Degrees of freedom': '3', 'Critical value': '7.82', 'P': '0.322', 'Result': 'not significant', 'Null hypothesis': 'accept'}, dict(board=['Edexcel', 'OCR'], table=[['182', '9'], ['51', '3'], ['70', '3'], ['17', '1']])),
 ('Critical Values', 'Degrees of freedom=5', {'Critical value': '11.07'}, dict(board=['Edexcel', 'OCR'], zero='Degrees of freedom', miss='', bad='Degrees of freedom=5; Your value=-3')),
 ('Critical Values', 'Degrees of freedom=3; Your value=9.12', {'Critical value': '7.815', 'Result': 'significant', 'Null hypothesis': 'reject'}, dict(board=['Edexcel', 'OCR'])),
 ('Critical Values', 'Test=t-test; Degrees of freedom=14; Your value=1.98', {'Critical value': '2.145', 'Result': 'not significant', 'Null hypothesis': 'accept'}, dict(board=['Edexcel', 'OCR'])),
 ('Critical Values', 'Test=Spearman; Number of pairs=24; Your value=-0.61', {'Critical value': '0.4070', 'Result': 'significant'}, dict(board=['Edexcel', 'OCR'], bad='Test=Spearman; Number of pairs=24; Your value=1.2', zero='Test=Spearman; Number of pairs=3', miss='Test=Spearman')),
 ('Critical Values', 'Test=Spearman; Number of pairs=17', {'Critical value': '0.4877'}, dict(board=['Edexcel', 'OCR'])),
 ('Critical Values', 'Test=Spearman; Number of pairs=30', {'Critical value': '0.3624'}, dict(board=['Edexcel', 'OCR'])),
 ('Critical Values', 'Test=Spearman; Number of pairs=45', {'Critical value': '0.2945'}, dict(board=['Edexcel', 'OCR'])),
 ('Critical Values', 'Test=Spearman; Number of pairs=60', {'Critical value': '0.2545'}, dict(board=['Edexcel', 'OCR'], bad='Test=Spearman; Number of pairs=61')),
 ('Critical Values', 'Test=t-test; Degrees of freedom=9; Significance level=0.1', {'Critical value': '1.833'}, dict(board='Edexcel')),
 ('Critical Values', 'Test=Spearman; Number of pairs=20; Significance level=0.1', {'Critical value': '0.3805'}, dict(board='Edexcel')),
 ('Critical Values', 'Degrees of freedom=4; Significance level=0.1', {'Critical value': '7.779'}, dict(board='Edexcel')),
 ('Critical Values', 'Test=t-test; Degrees of freedom=9; Significance level=0.01', {'Critical value': '3.250'}, dict(board='Edexcel')),
 ('Critical Values', 'Test=Spearman; Number of pairs=20; Significance level=0.01', {'Critical value': '0.5699'}, dict(board='Edexcel')),
 ('Critical Values', 'Degrees of freedom=4; Significance level=0.01', {'Critical value': '13.28'}, dict(board='Edexcel')),
 ('Critical Values', 'Test=Correlation; Number of pairs=12; Your value=0.6', {'Critical value': '0.5760', 'Result': 'significant'}, dict(board='Edexcel')),
 ('Critical Values', 'Degrees of freedom=4; Significance level=10 % (', {'Critical value': '7.779'}, dict(board='OCR')),
 ('Critical Values', 'Test=t-test; Degrees of freedom=9; Significance level=10 % (', {'Critical value': '1.833'}, dict(board='OCR')),
 ('Critical Values', 'Test=Spearman; Number of pairs=20; Significance level=10 % (', {'Critical value': '0.3805'}, dict(board='OCR')),
 ('Critical Values', 'Degrees of freedom=4; Significance level=2.5 % (', {'Critical value': '11.14'}, dict(board='OCR')),
 ('Critical Values', 'Test=t-test; Degrees of freedom=9; Significance level=2.5 % (', {'Critical value': '2.685'}, dict(board='OCR')),
 ('Critical Values', 'Degrees of freedom=4; Significance level=2 % (', {'Critical value': '11.67'}, dict(board='OCR')),
 ('Critical Values', 'Test=t-test; Degrees of freedom=9; Significance level=2 % (', {'Critical value': '2.821'}, dict(board='OCR')),
 ('Critical Values', 'Test=Spearman; Number of pairs=20; Significance level=2 % (', {'Critical value': '0.5218'}, dict(board='OCR')),
 ('Critical Values', 'Degrees of freedom=4; Significance level=1 % (', {'Critical value': '13.28'}, dict(board='OCR')),
 ('Critical Values', 'Test=t-test; Degrees of freedom=9; Significance level=1 % (', {'Critical value': '3.250'}, dict(board='OCR')),
 ('Critical Values', 'Test=Spearman; Number of pairs=20; Significance level=1 % (', {'Critical value': '0.5699'}, dict(board='OCR')),
 ('Critical Values', 'Degrees of freedom=4; Significance level=0.5 % (', {'Critical value': '14.86'}, dict(board='OCR')),
 ('Critical Values', 'Test=t-test; Degrees of freedom=9; Significance level=0.5 % (', {'Critical value': '3.690'}, dict(board='OCR')),
 ('Critical Values', 'Test=Spearman; Number of pairs=4; Significance level=10 % (', {'Critical value': '1.000'}, dict(board='OCR', bad='Test=Spearman; Number of pairs=20; Significance level=2.5 % (', miss='Test=Spearman; Number of pairs=4')),
 ('What P Means', 'this value=0.032', {'Result': 'significant', 'Null hypothesis': 'reject'}, dict(board=['Edexcel', 'OCR'], miss='', bad='this value=1.3', zero='P is=more; this value=0.01')),
 ('What P Means', 'P is=less; this value=0.05; It is about a=correlation', {'Result': 'significant', 'Null hypothesis': 'reject'}, dict(board=['Edexcel', 'OCR'])),
 ('What P Means', 'P is=more; this value=0.05', {'Result': 'not significant', 'Null hypothesis': 'accept'}, dict(board=['Edexcel', 'OCR'])),
 ('What P Means', 'this value=0.05', {'Result': 'significant', 'Null hypothesis': 'reject'}, dict(board='OCR')),      # (Edexcel's guide accepts there: sci_bioind_cases.py)
 ('What P Means', 'this value=0.032; Compare with=0.1', {'Result': 'significant', 'Null hypothesis': 'reject'}, dict(board='Edexcel')),
 ('What P Means', 'this value=0.032; Compare with=0.01', {'Result': 'not significant', 'Null hypothesis': 'accept'}, dict(board='Edexcel')),
 ('What P Means', 'this value=0.022; Compare with=10 % (', {'Result': 'significant', 'Null hypothesis': 'reject'}, dict(board='OCR')),
 ('What P Means', 'this value=0.022; Compare with=2.5 % (', {'Result': 'significant', 'Null hypothesis': 'reject'}, dict(board='OCR')),
 ('What P Means', 'this value=0.022; Compare with=2 % (', {'Result': 'not significant', 'Null hypothesis': 'accept'}, dict(board='OCR')),
 ('What P Means', 'this value=0.022; Compare with=1 % (', {'Result': 'not significant', 'Null hypothesis': 'accept'}, dict(board='OCR')),
 ('What P Means', 'this value=0.022; Compare with=0.5 % (', {'Result': 'not significant', 'Null hypothesis': 'accept'}, dict(board='OCR')),
 ('Which Test?', 'The data are=numbers; Categories or n=4', {'Statistical test': 'Chi-squared', 'Degrees of freedom': '3'}, dict(board=['Edexcel', 'OCR'], miss='', zero='The data are=numbers; Categories or n=1', work=['Chi-Squared Test', 'There is no difference between the observed'])),
 ('Which Test?', 'The data are=measurements; The groups are=different; Values in all=22', {'Statistical test': "Student's t-test (unpaired)", 'Degrees of freedom': '20'}, dict(board=['Edexcel', 'OCR'], miss='The data are=measurements', bad='The data are=measurements; The groups are=different; Values in all=2', work=['There is no difference between the two means'])),
 ('Which Test?', 'The data are=measurements; The groups are=the same; Number of pairs=9', {'Statistical test': "Student's t-test (paired)", 'Degrees of freedom': '8'}, dict(board='Edexcel', work=['The mean of the differences is zero'])),
 ('Which Test?', 'The data are=measurements; The groups are=the same; Number of pairs=9', {'Statistical test': "Student's t-test (paired)", 'Degrees of freedom': '8'}, dict(board='OCR', work=['There is no difference between the two means'])),
 ('Which Test?', 'The data are=2 measured; Number of pairs=15', {'Statistical test': 'Correlation coefficient (rs)'}, dict(board=['Edexcel', 'OCR'], work=["Use the form: Spearman's Rank"])),
]
# a question's words, and a form that they must find
# what a student of that board would type: it finds the form with the board's names
BOARD_WORDS = {
  'Edexcel': {'calibration': 'Calibration Line', 'beetroot': 'Calibration Line', 'recombinant': 'Linked Genes', 'linkage': 'Linked Genes', 'crossing over': 'Linked Genes',
    'frequency density': 'Histogram: Density', 'percentage error': 'Percentage Error', 'burette': 'Percentage Error', 'haemocytometer': 'Counting Cells', 'graticule': 'Eyepiece Graticule',
    'null hypothesis': 'Which Test?', 'minute ventilation': 'Minute Ventilation', 'tidal volume': 'Minute Ventilation', 'turgor pressure': 'Water Potential',
    'osmotic potential': 'Water Potential', 'plasmolysed': 'Water Potential', 'heterozygosity': 'Heterozygosity Index', 'bmi': 'BMI, Waist-to-Hip', 'waist': 'BMI, Waist-to-Hip',
    'tensile': 'Tensile Strength', 'plant fibres': 'Tensile Strength', 'dcpip': 'Vitamin C, DCPIP', 'vitamin c': 'Vitamin C, DCPIP', 'fick': "Fick's Law", 'rate of diffusion': "Fick's Law",
    'generation time': 'Growth Rate Constant', 'lincoln': 'Lincoln Index', 'capture': 'Lincoln Index', 'incomplete dominance': 'Genetic Cross', 'trophic': 'Trophic Efficiency',
    'index of diversity': 'Index of Diversity', 'percentage yield': 'Percentage'},
  'OCR': {'calibration': 'Calibration Line', 'beetroot': 'Calibration Line', 'recombinant': 'Linked Genes', 'linkage': 'Linked Genes', 'crossing over': 'Linked Genes',
    'frequency density': 'Histogram: Density', 'percentage error': 'Percentage Error', 'burette': 'Percentage Error', 'haemocytometer': 'Counting Cells', 'graticule': 'Eyepiece Graticule',
    'null hypothesis': 'Which Test?', 'polymorphic': 'Genetic Diversity', 'gene loci': 'Genetic Diversity', 'simpson': "Simpson's Index", 'evenness': "Simpson's Index",
    'species richness': "Simpson's Index", 'spirometer': 'Ventilation Rate', 'vital capacity': 'Ventilation Rate', 'compensation point': 'Gradient, y=mx+c',
    'transfer efficiency': 'Transfer Efficiency', 'biomass': 'Transfer Efficiency', 'chi squared': 'Chi-Squared Test', 'colony forming': 'Counting Cells',
    'index of diversity': "Simpson's Index"},
}
WORDS = {'pcr': 'PCR: Copies of DNA', 'amplified': 'PCR: Copies of DNA', 'polymerase chain reaction': 'PCR: Copies of DNA', 'cycles': 'PCR: Copies of DNA', 'copies': 'PCR: Copies of DNA',
 'sarcomere': 'Total of Many', 'myofibril': 'Total of Many', 'viable': 'Total of Many', 'seeds': 'Total of Many', 'total mass': 'Total of Many', 'ejection': 'Ejection Fraction',
 'proportional': 'In Proportion', 'restriction': 'Restriction Fragments', 'fragments': 'Restriction Fragments', 'plasmid': 'Restriction Fragments', 'surviving': '% of a % of a %',
 'malaria': '% of a % of a %', 'undiluted': 'Dilution, Stock', 'depth of the well': 'Counting Cells', 'genetic diagram': 'Genetic Cross', 'lethal': 'Genetic Cross', 'offspring phenotypes': 'Sex-Linked Cross',
 'epistasis': 'Sex-Linked Cross', 'each generation': 'Generations, x Number', 'atp': 'How Long ATP Lasts', 'per week': 'Rate'}
# the specification's calculation terms: each is among the first three science rows of HOME's search
TERMS = '''Dilution, Stock: dilution, stock solution, dilute, distilled water, make up solution
Serial Dilution: serial dilution, dilution series, tenfold dilution, tenfold
Mass in a Solution: mass of solute, mass dissolved
Rate: rate of reaction, enzyme rate, initial rate of enzyme, mean rate, rate of uptake, per hour, transpiration rate, rate of photosynthesis, rate of respiration, per kg of body mass, enzyme activity, growth rate, metabolic rate, rate of oxygen uptake
Rate=1/Time: time taken for starch, reciprocal, decolourise
Temperature, Q: temperature coefficient
Rf Value: pigment, amino acid chromatography, rf
DNA: % of Bases: adenine, guanine, cytosine, thymine, percentage of bases, complementary bases
DNA to Amino Acids: codon, amino acids, mrna, number of amino acids, polypeptide, triplet, intron, gene length, number of bases
Magnification: magnification, actual size, image size, real size, electron micrograph, drawing magnification
Scale Bar: scale bar, scale
Eyepiece Graticule: eyepiece graticule, stage micrometer, calibrate eyepiece, eyepiece
Mitotic Index: mitotic index, mitosis, cells in mitosis, root tip, length of cell cycle, cell cycle
Counting Cells: haemocytometer, colonies, agar plate, number of bacteria
Water Potential: water potential, solute potential, pressure potential, osmosis direction, turgid
Osmosis: Mass Change: osmosis, potato, sucrose solution, change in mass, isotonic
Surface Area: surface area, surface area to volume ratio, sphere, spherical, cube, cylinder, cuboid, spherical cell
Circle: Area: area of circle, zone of inhibition, clear zone, circular, field of view, cross sectional area, circumference
Cardiac Output: cardiac output, heart rate, stroke volume, beats per minute, cardiac cycle
Ejection Fraction: ejection fraction
Pulmonary Ventilation: pulmonary ventilation, tidal volume, breathing rate, spirometer, ventilation rate
Potometer, Bubble: potometer, transpiration, capillary tube, bubble, respirometer, water uptake
Index of Diversity: index of diversity, diversity, species richness, biodiversity, simpson
Meiosis: Combinations: meiosis, chromosome combinations, independent segregation, homologous chromosomes, random fertilisation, haploid
Mean and SD: standard deviation, mean, mean and standard deviation, normal distribution, variation
Do SD Bars Overlap?: error bars, overlap, sd bars
Production: net primary production, gross primary production, npp, gpp, respiratory loss
Consumers: net production of consumers, faeces, urine, secondary productivity, ingested food
Transfer Efficiency: efficiency of energy transfer, trophic level, energy transfer, food chain, efficiency
% of a %: percentage of a percentage, percentage of light
Respiratory Quotient: respiratory quotient, rq
Calorimeter: Energy: energy in biomass, calorimetry of biomass, chemical energy in biomass, dry mass energy
Total=Rate: forest area, total uptake
Light, Inverse Square: light intensity, inverse square, lamp distance
Speed (Impulse): speed of impulse, conduction velocity, nerve impulse, speed of conductance, saltatory conduction
Refractory Period: refractory period, frequency of impulses, action potential
Dose for Body Mass: dose, body mass, drug, injected, mg per kg
How Long ATP Lasts: atp, atp used, phosphocreatine
Hardy-Weinberg: hardy weinberg, heterozygous frequency, recessive allele, carriers, allele frequency, recessive phenotype
Allele Frequencies: gene pool, allele frequencies, genotype numbers
Three Alleles, ABO: multiple alleles, three alleles
Genetic Cross: genetic cross, monohybrid, dihybrid, dihybrid cross, punnett square, epistasis, phenotype ratio, expected ratio, codominant
Sex-Linked Cross: sex linkage, sex linked, haemophilia, colour blind, x chromosome
Blood Group Cross: blood group, abo
Probability: Multiply: probability, probability of a son
Mark and Recapture: mark release recapture, population size, recapture, marked
Quadrats, Density: quadrat, population density, stomatal density, stomata, percentage cover, transect, random sampling
Population Growth: population growth, cell divides, binary fission, doubling time, number of divisions, generation time, bacterial growth, how many times cell divides
Generations, x Number: generations, number of offspring
Growth Rate Constant: exponential growth, growth rate constant, exponential growth rate, log growth
Log Scale: log scale, logarithmic scale
PCR: pcr, polymerase chain reaction, copies of dna, dna amplification
Restriction Fragments: restriction, restriction enzyme, restriction endonuclease, recognition site, plasmid, gel electrophoresis, vntr
Which Test?: statistical test, null hypothesis, degrees of freedom
Chi: chi squared, chi, expected, observed, goodness of fit
t-Test: t test, student t test, two means, paired t test
Correlation: correlation, correlation coefficient
Spearman: spearman, spearman rank
Critical Values: critical value, critical values
What P Means: p value, probability due to chance, significant
Percentage: percentage, percent
Percentage Change: percentage change, percentage increase, percentage decrease, percentage difference, increase each year, mean increase per year
How Many Times: how many times, how many times greater, times faster, times larger
Total of Many: sarcomere, myofibril, seeds
In Proportion: directly proportional, proportional
Share in a Ratio: ratio
Gradient: gradient, straight line, intercept, slope, calibration line
Convert a Unit: convert units, nanometres, micrometres, unit conversion, standard form'''

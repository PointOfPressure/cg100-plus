# Maths: Simultaneous (Curves), long whole numbers, TOOLS while typing, Question

All of this is part of the + (CG100+'s own features). With the + off, the apps are CASIO's.

## Simultaneous (Curves)

CASIO's Simultaneous solves linear equations from a table. Simultaneous (Curves), a row of its own in Equation, takes two
to six equations of any kind in x, y, z, t, u and v, and shows every solution.

1. Open Equation, choose Simultaneous (Curves) and press OK.
2. Type each equation and press EXE. The = is SHIFT (. The letters other than x are with ALPHA.
3. Leave the fields you don't need empty: EXE on an empty one goes to Execute. Press EXE there.
4. FORMAT changes the answers between exact and decimal. AC stops a long search.

| | |
|---|---|
| ![Six equations at most](../shots/casio/curves-setup.png) | ![Every solution](../shots/casio/curves-two.png) |
| ![sin x and cos x: the first](../shots/casio/curves-wave.png) | ![... and that there are more](../shots/casio/curves-more.png) |

- Solutions come with the smallest x first. When there is no end of them, as for y=sin x and y=cos x, you get the ten with
  x nearest 0, the nearest first, then "More solutions". Angles follow the Deg, Rad or Gra setting.
- "There may be more solutions" means that the search could not prove that it found them all.
- "Not Found" means that the search found no point. It does not prove that there is none. "No Solution" does.
- Every equation needs an =, and there must be at least as many equations as letters.

## Long whole numbers

In Calculate, turn on SETTINGS > Unlimited Integers. Whole-number answers then show every digit, up to 2700 digits
(1000! has 2568). It works with + - × ÷, powers, factorials, brackets, GCD, LCM, MOD, nPr, nCr and roots that come out.
Ans and the letters A to Z keep every digit too. FORMAT shows the answer as ten digits.
SHIFT FORMAT > Prime Factorization splits it into primes. AC stops it. When the last factor is too long to split (over 18
digits, with no factor below 60000), the title says so.

![60! with all 82 digits](../shots/casio/big-factorial.png)

A line with anything else in it, such as π or sin, gives CASIO's usual answer. So does everything with the setting off.

## TOOLS and SETTINGS while typing

In CASIO's apps these keys do nothing while you type in a field. With the + on, in Equation, Solver, Graph&Table,
Statistics, Distribution, Recursion and Num Ineq:

- TOOLS keeps what you typed, as EXE does, and then opens the app's Tools menu.
- SETTINGS opens over the field. BACK returns to what you were typing.

If what you typed has a mistake in it, TOOLS shows the error first, as EXE does. In the Setup fields of Simultaneous (Curves) and of
Question, the two keys still do nothing while you type: press EXE first.

| | |
|---|---|
| ![TOOLS while a coefficient is typed](../shots/casio/tools-typing.png) | ![SETTINGS while a list is typed](../shots/casio/settings-typing.png) |

## Question

Question lists the topics, then the types of exam question in the topic you choose. Each has a picture.

1. Open Question from HOME.
2. Choose a topic, then a type. UP and DOWN move in a list; PAGE UP and PAGE DOWN move three rows.
3. EXE, OK, RIGHT or NEXT TAB opens the type's Setup. BACK there returns to the types, and BACK again to the topics.
4. To search all of them at once, press ALPHA and type a word from the question, such as PULLEY.

| | |
|---|---|
| ![The topics](../shots/casio/question-list.png) | ![A search](../shots/casio/question-search.png) |

The Further Maths topics show when Further Maths is chosen in System > CG100+ > My Subjects. The exam board there decides
which types a topic has.

![The types of one topic](../shots/casio/question-new.png)

The search also finds apps, settings and commands, below the types. EXE on one opens it as HOME's search does, and BACK
then goes to HOME's search with your word still there.

## How it was tested

These tests ran in the PC simulator:

| test | what it checks | passed |
|---|---|---|
| `simanytest.py` | every solution against SymPy or mpmath, every message and screen of Simultaneous (Curves) | 152 of 152 |
| `v200kinbigtest.py` | random lines and prime factors against Python's own whole numbers and fractions | 7927 of 7927 |
| `ux8test.py` | TOOLS, SETTINGS and CATALOG while typing | 121 of 121 |
| `v1solve2test.py` | the types, their search, what it opens, and their answers | 92 of 92 |
| `v110maths1test.py` | AQA Paper 1 questions, typed key by key, with our menus | 118 of 118 |
| `v110auditmathstest.py` | small fixes across the maths apps | 61 of 61 |
| `v1solvetest.py` | the first types and their answers | 128 of 128 |
| `v110edexceltest.py` | 22 real Edexcel exam questions, typed key by key | all 22 agree with the mark schemes |

**None of this has run on a real calculator in this version.** How long a hard search in Simultaneous (Curves) takes there is not known.

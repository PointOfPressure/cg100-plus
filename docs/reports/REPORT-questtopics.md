# QUESTTOPICS: Question's types, by topic

**In short:** Question opened on one list of 167 types (183 with Edexcel). It now opens on 29 topics, and each topic has its own short list.
**Nothing here has run on a real calculator yet.**

## What changed

- **Topics first:** 12 for A-level Maths (Algebra and Functions, Sequences and Series, Trigonometry, Differentiation, Integration, Circles and Vectors, Models and
  Iteration, Probability, "Distributions, Tests", Data and Histograms, Motion, Forces and Moments), then 17 that start "Further:". Every type is in one topic.
- **OK, EXE or RIGHT** opens a topic; BACK goes back to it, and BACK again leaves. A topic with one type opens that type at once.
- **Typing still searches every type**, from the topics and from inside one. Leaving a type found that way lands in its topic, with the type lit.
- **Coming back** to Question opens the topic and the type of last time.
- In a topic the title is its name, without "Further: ", which would be cut.

The code is in `cgos/src/question.c` (`topics[]`, `question_pick()`). A new type is given to a topic there; the suite fails if one has none.

![The topics and two of their lists, Light and Femboy Dark](../shots/questtopics/topics.png)

## Checks

- **New: tests/questtopictest.py, 140 checks:** every type in one topic, the topics and their lists with AQA and with Edexcel, the keys, the search, the scroll bar.
- `v110auditmathstest.py` walked the old list by arrows; it now finds its questions by the search.

## On a real calculator

- Opening Question, a topic and a type, and DOWN held in a long topic.

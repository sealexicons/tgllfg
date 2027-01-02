<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Review by fluent speakers

The readings of the [judged sample](measuring-correctness.md) were all written by a language model.
This document says how fluent speakers of Tagalog check them: what they are asked, in what order, how
their answers count, and how questions and answers are stored.

It was written before anyone answered. Later changes are listed at the [end](#changes-to-the-method).

## The speakers

- **Two or more**, so that it can be said how often they agree with each other.
- **Their first language matters.** Many people in the Philippines speak Tagalog or Filipino fluently,
  but grew up with another language. Those who grew up with Tagalog are preferred.
- **Each works alone.** They aren't told which meaning is on record, which one is the parser's, which
  sentences are doubtful, or what the others said.
- **No names in the repository.** They are speaker A, speaker B and so on. First language and level of
  education are given only if the speaker agrees.

## What they are asked

One sentence at a time, without grammar terms. The lines around it are shown if they come from the
same text and help to understand it.

| Question | Answers |
| --- | --- |
| Does it sound natural? | Yes, a bit odd, no, not sure |
| What can it mean? Choose all that fit. | Two to four meanings in English, "Something else", "Not sure" |
| For some sentences: *What does "sa bahay" tell you?* | Two to four answers, "Something else", "Not sure" |
| A comment | Never required, at most 1,000 characters |

They are told at the start that "he", "him" and "his" also stand for "she" and "her", because
Tagalog doesn't distinguish them, that there can be more than one right answer, and that A and B in
some sentences are two people in a textbook's dialogue. They are asked to answer from their own sense
of the language, without asking others or looking things up.

The app that asks them is in [`review/`](../../review/README.md).

**Why all that fit:** many sentences have two meanings. If only one could be chosen, a speaker who
sees both would seem to contradict the other.

**When a phrase is asked about:** only if two readings differ in what the phrase belongs to, and
their English translations don't show it well.

### Where the choices are from

| Role | The choice |
| --- | --- |
| `reading` | the reading on record. Always there, in both questions |
| `also` | another reading on record |
| `parser` | what the first parse says, if it was judged wrong |
| `other` | made up: it has the same words in other roles, another time, or another word. It should be wrong |

- The wording can differ from the translation on record, so that all the choices of a sentence look
  alike.
- **Some things can't be asked.** Two readings may mean the same in English, and a wrong parse may
  make no sense in it. `not_asked` then gives the reason.
- A speaker who often chooses `other` is guessing, or the choices are bad.
- **The choices were tried out** by a separate run of the model, which saw only the questions. It chose
  the reading on record for all 200 sentences, and one `other`, which was then replaced. Missing
  meanings that it named were added, as in "like (or want)". This tests the choices, not the readings,
  because it is the same model.

### Order

- Every speaker gets all 200 sentences in the same order. It is random, but always the same.
- The doubtful sentences are mixed into the first 60. So whoever stops early has seen them, and the
  clear sentences that were answered are a random part of all the clear ones.
- The choices of a sentence stand in random order too, the same for everybody.
- One sentence comes twice, once in capitals: *Kumbidado ka ba?*

**These are only the sentences that parse.** The review says whether the readings are right, and so
how far the figure for correct parses can be trusted. It says nothing about other sentences.

## How the answers count

For each speaker and sentence, in the question about the meaning:

| Result | When |
| --- | --- |
| confirmed | the speaker chose `reading` or `also`, whatever else was chosen |
| contradicted | neither was chosen, but another choice or "Something else" was |
| not sure | "Not sure" was chosen |

The question about a phrase counts the same way, but apart. "Not sure" is counted apart and isn't
part of the percentages.

**What is reported**, with 95% intervals:

- how many clear readings each speaker confirms, and what they say about the doubtful ones;
- how often two speakers have the same result for a sentence that both answered;
- how many sentences sound odd or unnatural. This is about the source and not about the reading, so
  it changes no figure;
- how often each speaker chose an `other`.

**What happens to the record:**

- **Two speakers contradict it:** the reading is changed, with the speakers as the source in
  `changed`, and the parse is compared with the new reading.
- **They disagree with each other**, or only one has answered and contradicts it: the sentence is
  looked up again. If no source settles it, it becomes doubtful.
- **A parse that was judged wrong** is compared again if a speaker chose `parser` and not `reading`.
  If a speaker chose both, it stays wrong: the parser's meaning is often only less exact.
- **A doubtful sentence** becomes clear if two speakers agree.

Changes to the record follow the answers only after the comments have been read. A comment can show
that the question was misunderstood.

## The files

`data/tgl/correctness/review-choices.jsonl` has the choices, one sentence a line:

| Field | Content |
| --- | --- |
| `text` | the sentence, as in `audit-sample.jsonl` |
| `before`, `after` | lines around it |
| `meaning` | the choices, each with `role` and `english` |
| `goes` | the question about a phrase: `ask`, and `choices` like those of `meaning` |
| `not_asked` | for `also` or `parser`: why no choice shows it |

### Questions

`tgllfg audit questions --out FILE` writes the questions for the app, as JSON. The same input gives the
same file. It doesn't show the role of a choice or which sentences are doubtful.

```json
{
  "format": 1,
  "questions": [
    {
      "id": "0123456789",
      "text": "Kumain si Ana sa bahay.",
      "before": [],
      "after": [],
      "meaning": [
        {"id": "01234567", "english": "Ana will eat at home."},
        {"id": "89abcdef", "english": "Ana ate at home."}
      ]
    }
  ]
}
```

Some questions also have `goes`, with `ask` and `choices`. The number of a question comes from its
sentence, and that of a choice from the sentence and the English. So an answer can't end up with a
choice whose wording was changed after it was given.

### Answers

One answer a line, as JSON:

| Field | Content |
| --- | --- |
| `speaker` | a capital letter |
| `question` | the number of the question |
| `natural` | `yes`, `odd`, `no` or `unsure` |
| `meaning` | the numbers of all choices that fit. Also `else` for "Something else", or only `unsure` |
| `goes` | the same for the question about a phrase, if there is one |
| `comment` | left out if empty |
| `at` | when it was last changed, as in `2027-01-05T10:00:00Z` |

Answers that don't fit the questions are rejected when they are read.

The speakers' answers are in `data/tgl/correctness/speaker-answers.jsonl`. There is no such file until
somebody has answered.

### From the app to the figures

1. Export the answers from the [app](../../review/README.md#commands).
2. `tgllfg audit answers --import FILE` checks them and saves them in place of the earlier ones. If one
   doesn't fit, nothing is saved. Answers of speaker `Z`, a letter for trying out the app, are left out.
3. Read the comments before you commit the file, and take out names. A later import brings them back,
   so look at the changes again then.
4. `tgllfg audit answers` prints the figures under
   [What is reported](#how-the-answers-count), with 95% intervals. With `--list` it also shows what
   each speaker said about every sentence that may change the record: those that a speaker contradicts,
   the doubtful ones, those where a speaker chose `parser` and not `reading`, and those with a comment.

Two speakers are compared in the sentences that both answered. If one of them wasn't sure, the sentence
is counted apart. This comparison and the count of made-up choices (`other`) are only about the
meanings, because few sentences ask about a phrase. `--list` shows both questions.

## Changes to the method

None yet.

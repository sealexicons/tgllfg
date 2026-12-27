<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Unknown capitalized words are guessed to be names

A capitalized word that the lexicon lacks is analyzed as a noun when only a name would
explain the capital, and `GUESS=NAME` in the f-structure marks the guess. Names are an open
class: whether *Kumain si Patrick* parses should not depend on someone having listed
*Patrick*.

A capital says nothing on the first word of a sentence or in all-capitals text. Capitalized
words next to each other are one name when each is unknown or a plain noun (*Jose Rizal*,
*Tatay Pedro*), even if the lexicon has all of them. So are capitalized words joined by
hyphens (*Anna-Liza*, *May-Ann*), a title or initial with what follows it (*Dr. Santos*,
*Jose P. Rizal*), and names joined by a link such as *dela* (*Juan dela Cruz*). A second
capital right after the first word is evidence, so these are recognized at the start of a
sentence too. They also carry `GUESS=NAME`, because the lexicon doesn't list them.

A name belongs in the lexicon only when it needs something the guess can't give:

- a feature, such as `SEM_CLASS` on days and months
- a place at the start of a sentence, as a name of one word
- lower-case or all-capitals text, or a linker (*Pedrong matulog*)

So the plain names have left the lexicon, except twelve that a sentence in the audit corpus
needs for one of these reasons (#294). Those are listed in `names.yaml`, not among the nouns.

A name can also be spelled like a word that the lexicon has as something else. Right after a
marker for persons (*si*, *ni*, *kay*, *sina*, *nina*, *kina*) or a title with its period, a
capital makes such a word a name: *si Lalo*, *Dr. Magpayo* (#319). The exceptions are days,
months and other nouns with features of their own, and a word that a linker ties to the name
after it (*si Mahal na Ana*). *Nina* is a name wherever a capital counts, because lower-case
*nina* is only a marker, but not before another capital (*Bahay Nina Juan*).

## Considered Options

- Adding names to the lexicon one by one. This never ends.
- Continuing to skip unknown names. The sentence may then parse, but with the wrong
  people in it: in *si Sally kahapon*, "yesterday" became the subject.
- Joining names with a grammar rule. The parser doesn't see capitals, and lexicon entries
  don't say which nouns are names.

## Consequences

- A known word inside a longer name is no longer analyzed by itself. Days, months and other
  nouns with features of their own are never joined.
- A capitalized misprint or foreign word is also taken for a name.
- People are not told from places.
- Some sentences that parsed only because a name was skipped no longer parse.
- `Kumain si Ana.` parses, but `kumain si ana.` and `Ana ang pangalan ko.` don't.
- A lexicon search finds no names, except the few that are listed.
- A linker on an unknown name can't be split off: *Litang* is taken as the name, because
  names such as *Candong* do end in *-ng*.

Details: module docstring of `tlbe/src/tgllfg/morph/names.py`.

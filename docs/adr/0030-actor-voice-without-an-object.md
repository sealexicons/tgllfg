<!--
Copyright (c) 2025-2026 G & R Associates LLC
SPDX-License-Identifier: MIT OR Apache-2.0
-->

# Actor-voice verbs don't need an object

Every transitive verb in actor voice has two frames, one with an object and one without:
*Nag-aaral siya ng Tagalog* and *Nag-aaral siya* are both complete. Tagalog leaves an
indefinite object out freely, so this is a fact about the voice, not about particular verbs.
No root is marked as needing its object, because none was found that does.

When a verb has no object, a parse is rejected if a *ng* phrase is attached as the owner of
something that can't have one: a pronoun, a demonstrative, a headless relative, or (for a
common noun) a person's name. In *Naglinis siya ng bahay* the house is what she cleaned.
When two verbs could take the object, the nearer one is ranked first: in *Kumain ang
naglinis ng bahay* the house was cleaned.

A *naka-* word that also names a state keeps the verb reading only with an object:
*Nakahanda na ang pagkain* says that the food is ready.

## Considered Options

- Marking roots one at a time with `AV_ABSOL`, as before. Of 263 transitive roots, 30
  had the mark, and each new text turned up more that needed it.
- Forbidding pronouns to have an owner anywhere. This is right in principle, but dozens of
  audit sentences lost their only parse, because the wrong attachment stands in for
  constructions that the grammar lacks (*Pumunta siya ng opisina*).
- Stating the check as an equation. The equation language can't negate two conditions
  together, and a verb's transitivity isn't in the f-structure.

## Consequences

- A noun can have an owner, so *Nag-aral ang bata ng Tagalog* has a second, lower-ranked
  parse about "the child of Tagalog". *Nagturo ang anak ng kapitbahay* "the neighbor's
  child taught" needs that structure, and nothing in the grammar tells the two apart.
- After a *sa* phrase with a common noun, a *ng* phrase is read as the noun's owner, even
  in *Nagturo siya sa mga bata ng Ingles*. Verbs of giving and getting are marked
  `GIVE_CLASS`, so that *Nagbigay siya sa bata ng libro* comes out right.
- Where the verb has its object, an impossible owner isn't rejected, but it puts a parse
  after others that are ranked equal (#288): in *Kumain ka ng balat ng lechon* the skin
  belongs to the roast pig, not to *ka*.
- A plural pronoun can be joined by a *ng* phrase for a person: *kami ng asawa ko* "my spouse
  and I". Nouns for people have `SEM_CLASS: PERSON` (#288).
- `AV_ABSOL` no longer affects ordinary actor-voice clauses. It still allows object voice
  without an actor, and a *ng* actor on its own (*Naalala ko*).

Details: module docstring of `tlbe/src/tgllfg/lmt/unclaimed_object.py`.

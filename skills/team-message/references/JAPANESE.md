# Japanese in team messages

For messages between colleagues, not for customers. App strings follow `translate-locales` and its own language notes.

## Contents

- [Register](#register)
- [Into Japanese](#into-japanese)
- [Out of Japanese](#out-of-japanese)

## Register

Polite but plain: です/ます throughout, with no switching to だ/である partway.

- Match the reader. If the thread is relaxed, short です/ます sentences are enough. Heavy honorifics such as させていただきたく存じます reads as distant between colleagues.
- Address people as the thread does, usually name + さん. Keep the spelling they use for themselves, and never guess the kanji for a name written in Latin letters.
- Don't write あなた. Use the name, or leave the subject out when it is obvious.
- An opener such as お疲れ様です suits a new message. Skip it on the fifth reply in a thread.
- Use full-width 。、「」 in Japanese sentences. IDs, times, and URLs stay half-width.

## Into Japanese

**Some polite phrases change the answer.** Check that the translation commits the user to exactly what the original did.

| The user means | Use | Not |
| --- | --- | --- |
| "I'm looking into it" | 確認しています / 調査中です | 検討します, which often reads as a polite no |
| "It isn't supported" | 対応していません | 難しいです, which leaves it open whether it can be done |
| "As far as I know" | 私の知る限りでは | Leaving it out, which turns a guess into a fact |
| "We could look at it" | 対応できるか確認できます | 対応します, which is a promise |
| "Please do X" | Xしていただけますか / Xをお願いします | Xしてください when it is a favor and not a step |

- **Ask for one thing per sentence.** Japanese lets a request trail off. End with the question itself: 〜でしょうか or 〜いただけますか.
- **Numbered steps can use 〜します or 〜してください.** Choose one and keep it for the whole list.
- **Button and menu names go in 「」**, exactly as the Japanese screen shows them. If the reader's screen is in English, keep the English label in 「」.
- **A weekday helps when the day matters:** 10/30(金). Add one only when the year is certain, and work it out with `date`, never from memory. Add 日本時間 when the reader might take the time as another zone's.
- **Say who acts when it isn't obvious.** "It was deleted" needs a subject if the reader might think they did it: システム側で削除されました.

## Out of Japanese

**The missing subject is the most common mistake.** 削除しました may mean the writer, the customer, or the system deleted it. Take the subject from the thread. If the thread doesn't settle it, translate with the likeliest one and flag it in the notes, outside the translation: "it doesn't say who deleted it; probably the shop".

- **Keep the strength of the statement.** かもしれない is "might", はず is "should, as far as I know", and と思う is "I think". None of them is a finding.
- **Hear the soft no.** ちょっと厳しいです, できれば避けたいです, and 難しいかと思います mean the writer doesn't want to do it. Translate the sentence, then say so in a note.
- **Watch what a negative covers.** 必要ないと思います is "I don't think it's needed". 全部は and 必ずしも with a negative mean "not all" and "not always".
- **Keep each speaker separate** when several people's replies were pasted together.
- **Translate the tone, not the fillers.** 取り急ぎ is "for now" or "quick note". お疲れ様です has no English equivalent, so leave it out.
- **Leave a product term you can't identify in Japanese**, with your reading beside it. The user can search for the original word, but not for your guess.

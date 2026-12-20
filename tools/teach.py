"""Make the training data for the tone network: everyday sentences, labelled by two teachers.

    python tools/teach.py write [calls]   a larger model writes sentences and scores them
                                          -> data/net/sentences.tsv   sentence <tab> j c a s f u   (0-9 each)
    python tools/teach.py sarcasm         a held-out set of sarcastic sentences, scored by what is meant
                                          -> data/net/sarcasm.tsv
    python tools/teach.py lessons [calls] lessons in sarcasm: sarcastic sentences, each with a sincere twin that
                                          opens the same way and means it
                                          -> data/net/sarcasm-train.tsv   sentence <tab> scores <tab> s or p
    python tools/teach.py lessons2 [calls] a second round, for variety: many voices, many kinds of trouble, and twins
                                          that change as few words as they can   -> data/net/sarcasm-train2.tsv
    python tools/teach.py lessons3 [calls] sarcasm with no pleasant word, each with a plain twin  -> the same file
    python tools/teach.py lessons4 [calls] a third round for every mood: twins that differ by a deciding word, warm
                                          messages with sarcastic twins, new kinds of sarcasm
                                          -> data/net/lessons-train3.tsv  (kinds m, g, s, p)
    python tools/teach.py kindly [calls]  warm, sincere messages with no twin  -> the same file (kind k)
    python tools/teach.py swearing [calls] swearing and insults in every mood  -> data/net/swearing-train.tsv (kind w)
                                          (add "hostile" for a pass of hostile swearing only)
    python tools/teach.py slang [calls]   chat slang and interjections in every mood  -> data/net/slang-train.tsv (kind c)
    python tools/teach.py caps [calls]    lines typed in capitals, in every mood  -> data/net/caps-train.tsv (kind u)
    python tools/teach.py lessons5 [calls] sarcasm with sincere twins in chat style, capitals, swearing  -> data/net/sarcasm-train4.tsv
    python tools/teach.py lessons6 [calls] worried questions, feelings turned by but, emoticons  -> data/net/lessons-train5.tsv (q, b, e)
    python tools/teach.py lessons7 [calls] worry (questions, plain lines) and contrast, each with a twin
                                          -> data/net/lessons-train6.tsv (wq, pq, ws, ps, xb, ob)
    python tools/teach.py lessons8 [calls] [nqtmrk] a feeling felt and the same word only named; a complaint put as a question and
                                          a plain question that opens the same; warmth after a question and mock praise
                                          after a complaint  -> data/net/lessons-train7.tsv (nf, nn, cq, aq, tw, tx)
                                          (a third argument, some of the letters n q t, writes those kinds only; and
                                          r: a feeling named as what a screen shows; m: tw and tx typed into the page
                                          about the page; k: the same with no sarcastic twin, aq and tw)
    python tools/teach.py lessons9 [calls] [pxalw] praise that is meant and opens as mock praise does, with no twin (p);
                                          the same with a mock twin (x); a question that names the feeling a page
                                          shows, and an angry one that opens the same (a); as p, about a daily nuisance
                                          that went well (l); praise of a few words (w)
                                          -> data/net/lessons-train8.tsv (pp, px, aq, cq)
    python tools/teach.py blind [files]   the second teacher: every line read again by somebody who sees only the line
                                          -> data/net/blind-<file>  (sentence <tab> nine scores: the six, sarcasm, worry, mixed)
    python tools/teach.py settle [files]  a better reader, for the lines the writer and that reader take for opposite things
                                          (add "count" to see how many, and ask nothing)  -> the same files
    python tools/teach.py score FILE      the larger model scores sentences somebody else wrote
                                          (FILE: lines of  s-or-p <tab> sentence)  -> the same name, .tsv

The models are reached through the gateway key in .env.local (see tools/serve.py).
Every step can be stopped and run again: it carries on from what is already on disk.
The six scores are joy, calm, anger, sadness, fear, urgency.
"""
import glob
import json
import os
import random
import re
import sys
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from serve import ANSWER_MODEL, ANSWER_URL, KEY, ROOT   # noqa: E402

NET = os.path.join(ROOT, 'data', 'net')
PER_CALL = 50
SCENES = ['a text to a friend', 'a work email', 'a note to yourself', 'a complaint to a company', 'a family group chat',
          'a diary line', 'a team chat at work', 'a request for help', 'an apology', 'good news', 'travel plans',
          'school or study', 'a worry about health', 'small talk about the weather', 'shopping and errands',
          'an online review', 'a late-night thought', 'sports', 'cooking and food', 'moving house', 'looking for a job',
          'a pet', 'money', 'trouble with a computer or phone', 'a deadline', 'a message to a neighbour']
RULES = (
    'You write training data for a tone classifier. Write {n} different short sentences (4 to 14 words), the way '
    'people really type them: {scene}. Plain everyday English, ordinary punctuation, no names of real people or '
    'brands, no emoji. Mix lower case and normal capitals.\n'
    'Tones, roughly: a quarter neutral (plain facts, plain questions); the rest spread evenly over joy, calm, '
    'anger, sadness, fear and urgency, at mild, clear and strong levels. Now and then let a negation turn the '
    'feeling over ("not happy", "no longer scared"), use a softener or intensifier ("a bit", "so", "really"), '
    'or be sarcastic (pleasant words, the opposite meant). Do not count; just keep the mix varied.\n'
    'Work these words in, each at least once across the set: {seeds}.\n'
    'After each sentence give six scores from 0 to 9 for what the writer feels: joy, calm, anger, sadness, fear, '
    'urgency. Score what is meant, not the literal words. A neutral sentence is 0 0 0 0 0 0.\n'
    'Format: number the lines 1 to {n}, one sentence per line, nothing else:\n1. sentence|j c a s f u'
)
SARCASM = (
    'You write test data for a tone classifier. Write {n} different short sarcastic sentences (4 to 14 words), the '
    'way people type them: the words sound pleasant or grateful, the meaning is annoyed, fed up or disappointed. '
    'Everyday situations, plain English, no names, no emoji.\n'
    'After each sentence give six scores from 0 to 9 for what the writer really feels: joy, calm, anger, sadness, '
    'fear, urgency.\nFormat: number the lines 1 to {n}, one sentence per line, nothing else:\n1. sentence|j c a s f u'
)
LESSON = (
    'You write training data for a tone classifier that must tell sarcasm from sincerity. Write {n} pairs of '
    'short sentences (5 to 14 words), the way people type them: {scene}.\n'
    'In each pair:\n'
    'S is sarcastic: the words sound pleased, grateful or impressed; the writer is annoyed, let down or fed up.\n'
    'P is sincere and pleased: it starts with the same two or three words as its S, and the writer really is '
    'glad, grateful or impressed. P is never a complaint.\n'
    'Kind of sarcasm for this set: {style}. Vary the openings: no more than two pairs may start the same way. '
    'Plain everyday English, ordinary punctuation, no names of real people or brands, no emoji, no quotation marks. '
    'Work some of these words in: {seeds}.\n'
    'After each sentence give six scores from 0 to 9 for what the writer really feels: joy, calm, anger, sadness, '
    'fear, urgency.\n'
    'Format: number the lines 1 to {lines}; odd lines are S, even lines are P; nothing else:\n'
    '1. S|sentence|j c a s f u\n2. P|sentence|j c a s f u'
)
STYLES = ['mock gratitude (thanks for, so kind of you, much appreciated)', 'mock praise (great job, nice work, well done, top marks)',
          'feigned delight (love how, love when, so glad, thrilled, my favourite)', 'dry understatement (only a small delay of three weeks)',
          'mock surprise (what a surprise, who could have guessed, shocking)', 'mock admiration (brilliant idea, genius move, how clever)',
          'feigned good luck (lucky me, just what I needed, perfect timing)', 'mock politeness (how thoughtful, how lovely, how generous)',
          'deadpan agreement (sure, because that always works; of course, why not)', 'a mix of all kinds, with openings nobody would expect']
# The second round.  The first taught the sarcasm the larger model writes by habit; hand-written sarcasm was
# still read poorly.  So: other voices, the trouble told in other ways, and twins that differ by a few words.
LESSON2 = (
    'You write training data for a tone classifier that must tell sarcasm from sincerity. Write {n} pairs of '
    'short sentences (5 to 14 words) in the voice of {voice}, about {scene}.\n'
    'In each pair:\n'
    'S is sarcastic: the words sound pleased, grateful or impressed, but one detail shows the writer is annoyed '
    'or let down. In this set the detail is: {trouble}.\n'
    'P is sincere and pleased: it keeps the opening of its S, changes as few words as it can, and the detail is '
    'now a good one. P is never a complaint.\n'
    'Every pair opens with a different word. Avoid the stock openings (Oh great, Thanks for, Love how, So glad): '
    'use each at most once. Plain everyday English, ordinary punctuation, no names of real people or brands, '
    'no emoji, no quotation marks. Work some of these words in: {seeds}.\n'
    'After each sentence give six scores from 0 to 9 for what the writer really feels: joy, calm, anger, sadness, '
    'fear, urgency.\n'
    'Format: number the lines 1 to {lines}; odd lines are S, even lines are P; nothing else:\n'
    '1. S|sentence|j c a s f u\n2. P|sentence|j c a s f u'
)
# Sarcasm with no pleasant word in it is a question or a flat statement (who needs sleep anyway).  Its twin is
# not praise but a plain line that opens the same way.  Without these the network took "who are you?" for anger.
LESSON3 = (
    'You write training data for a tone classifier that must tell sarcasm from a plain remark. Write {n} pairs of '
    'short sentences (4 to 12 words) in the voice of {voice}, about {scene}.\n'
    'In each pair:\n'
    'S is sarcastic without any pleasant word: a calm statement or a question that means the opposite of what it '
    'says. It opens with a word such as who, what, how, why, where, sure, right, because, of course, as if, like, yes.\n'
    'P is a plain question or statement that opens with the same one or two words as its S and means only what it '
    'says. It carries no feeling at all: it asks for a fact or states one.\n'
    'Every pair opens differently. Plain everyday English, ordinary punctuation, no names of real people or brands, '
    'no emoji, no quotation marks. Work some of these words in: {seeds}.\n'
    'After each sentence give six scores from 0 to 9 for what the writer really feels: joy, calm, anger, sadness, '
    'fear, urgency. A plain line is 0 0 0 0 0 0.\n'
    'Format: number the lines 1 to {lines}; odd lines are S, even lines are P; nothing else:\n'
    '1. S|sentence|j c a s f u\n2. P|sentence|j c a s f u'
)
TROUBLES = ['bad timing: the thing came too late, too early, or at the worst moment',
            'a very small amount or effort described as generous',
            'the result made things worse, or broke something else',
            'a favour that turned out to be no favour at all',
            'something unpleasant described with a pleasant word, and named plainly',
            'the same nuisance happening yet again',
            'a long wait or delay, stated as a number',
            'mock praise for oneself after a silly mistake',
            'a request granted in a way that is no use',
            'no pleasant opening word at all: a calm statement or a question that means the opposite']
VOICES = ['a dry office worker', 'a tired parent', 'a student in a shared flat', 'a retired teacher', 'a nurse after a night shift',
          'a commuter', 'a new homeowner', 'a shop assistant', 'a freelancer chasing a payment', 'a grandparent on the phone',
          'a traveller at an airport', 'a cook in a busy kitchen', 'a tenant writing to a landlord', 'a football fan',
          'a gardener', 'someone texting a sibling', 'a customer writing a review', 'a teenager', 'a cyclist', 'a dog owner']
# The third round, for every mood and not only sarcasm.  (1) Twins that differ by one to three deciding words, one
# for each way the network mixed moods up: fear and sadness, calm and plain, a request and an urgent one, a feeling
# turned over or turned down.  (2) Warm, sincere messages (thanks, sympathy, apology, encouragement), each with a
# sarcastic twin.  (3) Kinds of sarcasm the first two rounds did not ask for.
TURN = (
    'You write training data for a tone classifier that must notice the word that decides a feeling. Write {n} pairs '
    'of short sentences (4 to 14 words) in the voice of {voice}, about {scene}.\n'
    'In each pair, A and B are the same sentence except for one to three words, and those words change the feeling: '
    '{turn}.\n'
    'Every pair opens differently. Plain everyday English, ordinary punctuation, no names of real people or brands, '
    'no emoji, no quotation marks. Work some of these words in: {seeds}.\n'
    'After each sentence give six scores from 0 to 9 for what the writer really feels: joy, calm, anger, sadness, '
    'fear, urgency. A plain line is 0 0 0 0 0 0.\n'
    'Format: number the lines 1 to {lines}; odd lines are A, even lines are B; nothing else:\n'
    '1. A|sentence|j c a s f u\n2. B|sentence|j c a s f u'
)
TURNS = ['A is scared or anxious about what may happen; B is sad about what has happened',
         'A is sad; B is calm and at peace',
         'A is calm and content; B is a plain fact with no feeling at all',
         'A is a plain request; B is the same request made urgent without shouting (today, now, before noon, right away)',
         'A is angry; B is only disappointed and a little sad',
         'A is happy; B is relieved and calm',
         'A has a feeling; B turns it over with a negation (not, no longer, never, hardly, nothing)',
         'A has a strong feeling; B softens it (a bit, a little, slightly, kind of, somewhat)',
         'A has a mild feeling; B makes it strong (so, really, absolutely, completely, never been more)',
         'A is glad about something coming; B is anxious about the same thing',
         'A is angry at someone; B is scared of them',
         'A is a plain question; B is an annoyed question',
         'A is plain news; B is the same news told with grief',
         'A is mixed (glad and worried at once, or relieved and sad); B keeps only one of the two feelings',
         'A is urgent and scared; B is calm and in no hurry',
         'A is a calm description of a place or a moment; B is the same scene told with dread']
WARM = (
    'You write training data for a tone classifier that must read warm, sincere messages right. Write {n} pairs of '
    'short sentences (4 to 16 words) in the voice of {voice}. In this set the message is: {warmth}.\n'
    'In each pair:\n'
    'G is sincere and warm: the writer means every word.\n'
    'S is its sarcastic twin: it keeps the opening of G, changes as few words as it can, and the writer is annoyed '
    'or let down.\n'
    'Every pair opens differently. Plain everyday English, ordinary punctuation, no names of real people or brands, '
    'no emoji, no quotation marks. Work some of these words in: {seeds}.\n'
    'After each sentence give six scores from 0 to 9 for what the writer really feels: joy, calm, anger, sadness, '
    'fear, urgency.\n'
    'Format: number the lines 1 to {lines}; odd lines are G, even lines are S; nothing else:\n'
    '1. G|sentence|j c a s f u\n2. S|sentence|j c a s f u'
)
WARMTH = ['thanks for help, a favour or a gift', 'an apology that means it', 'sympathy for a loss, an illness or bad news',
          'encouragement before something hard', 'congratulations on good news', 'comfort and reassurance',
          'missing someone, or love for family and friends', 'pride in someone', 'a kind welcome or a warm goodbye',
          'praise for work done well', 'relief that someone is safe or well', 'gratitude to a stranger, a teacher or a neighbour']
STYLES3 = ['backhanded compliments', 'rhetorical questions that complain', 'over-the-top enthusiasm about a chore or a nuisance',
           'a cheerful remark followed by a flat fact that undoes it', 'mock pride after a small disaster',
           'sarcastic thanks to a machine, an app, a service or the weather', 'sarcastic advice that would make things worse',
           'sarcasm about waiting, queues and being put on hold']
LESSON4 = (
    'You write training data for a tone classifier that must tell sarcasm from sincerity. Write {n} pairs of '
    'short sentences (5 to 14 words) in the voice of {voice}, about {scene}.\n'
    'In each pair:\n'
    'S is sarcastic, in this style: {style}. The writer is annoyed, let down or fed up.\n'
    'P is sincere: it keeps the opening of its S, changes as few words as it can, and means what it says. P is never '
    'a complaint.\n'
    'Every pair opens with a different word. Plain everyday English, ordinary punctuation, no names of real people or '
    'brands, no emoji, no quotation marks. Work some of these words in: {seeds}.\n'
    'After each sentence give six scores from 0 to 9 for what the writer really feels: joy, calm, anger, sadness, '
    'fear, urgency.\n'
    'Format: number the lines 1 to {lines}; odd lines are S, even lines are P; nothing else:\n'
    '1. S|sentence|j c a s f u\n2. P|sentence|j c a s f u'
)
# Warm messages on their own.  With a sarcastic twin for every warm one, the network learned that a warm opening is
# as often sarcastic as not, and read one warm message in five as anger.  Most warm messages are meant.
KIND = (
    'You write training data for a tone classifier that must read warm, sincere messages right. Write {n} different '
    'short messages (4 to 16 words) in the voice of {voice}. In this set the message is: {warmth}.\n'
    'Every message is sincere: the writer means every word. Some mention a hard thing (an illness, a loss, a mistake, '
    'a bad day), as kind messages often do. Every message opens differently. Plain everyday English, ordinary '
    'punctuation, no names of real people or brands, no emoji, no quotation marks. Work some of these words in: {seeds}.\n'
    'After each message give six scores from 0 to 9 for what the writer really feels: joy, calm, anger, sadness, '
    'fear, urgency.\n'
    'Format: number the lines 1 to {n}; nothing else:\n'
    '1. message|j c a s f u'
)
# Swearing and insults (data/swearing.txt).  The font did not know a single swear word, so "What the hell is
# happening you bitch!" read as joy: "you" and "!" lean warm, and "bitch" was nothing.  People swear in every mood,
# so the lessons do too: at someone, at a thing, for joy, in fright, in despair, in a hurry, between friends.
SWEAR = (
    'You write training data for a tone classifier that must read swearing and insults right. People swear in every '
    'mood, and the classifier has to learn how each line is meant. Write {n} different short messages (3 to 14 words) '
    'in the voice of {voice}, about {scene}. In this set the writer is: {mood}.\n'
    'Use ordinary swear words and insults the way people really type them, for example: {seeds}. Every message has '
    'at least one. Never use a slur about race, religion, nationality, sex, sexuality or disability, and no threats of '
    'real violence. Every message opens differently. Plain everyday English, ordinary punctuation, no names of real '
    'people or brands, no emoji, no quotation marks.\n'
    'After each message give six scores from 0 to 9 for what the writer really feels: joy, calm, anger, sadness, fear, '
    'urgency.\n'
    'Format: number the lines 1 to {n}; nothing else:\n'
    '1. message|j c a s f u'
)
SWEARS = ['angry at a person, with an insult or a swear word aimed at them',
          'furious about a thing, a machine or a situation, swearing at it',
          'thrilled or delighted, swearing for joy (holy shit, hell yeah, fuck yes)',
          'amazed or impressed, swearing in admiration',
          'shocked or frightened, swearing in alarm',
          'sad, hurt or worn out, swearing in despair',
          'in a hurry, swearing about time running out',
          'calm and relaxed, swearing casually between friends, with no anger at all',
          'teasing a friend with a mild insult, plainly fond of them',
          'sarcastic, with a swear word: the words sound pleased, the writer is fed up',
          'relieved, swearing with relief',
          'half the messages angry insults aimed at someone, half friendly messages that use the same words']
# Chat slang and interjections (data/slang.txt): "omg we did it", "smh he forgot again", "idk what to do anymore" and
# "pls help asap" all read as nothing, since the font knew none of these words.
SLANG = (
    'You write training data for a tone classifier that must read chat messages right. Write {n} different short '
    'messages (2 to 14 words) in the voice of {voice}, about {scene}, typed the way people text: chat abbreviations and '
    'interjections, often lower case, sometimes without apostrophes. In this set the writer is: {mood}.\n'
    'Use these words, each at least once across the set: {seeds}. Every message has at least one such word. No names of '
    'real people or brands, no emoji, no quotation marks. Every message opens differently.\n'
    'After each message give six scores from 0 to 9 for what the writer really feels: joy, calm, anger, sadness, fear, '
    'urgency. A plain message is 0 0 0 0 0 0.\n'
    'Format: number the lines 1 to {n}; nothing else:\n'
    '1. message|j c a s f u'
)
SLANGS = ['delighted or laughing', 'excited about good news', 'annoyed or fed up', 'angry at someone', 'sad or lonely',
          'worried or scared', 'in a hurry, asking for something now', 'calm and relaxed, chatting', 'plain: asking or telling a fact',
          'sarcastic: the words sound pleased, the writer is fed up', 'grateful', 'disgusted or let down']
# A fourth round of sarcasm (2 December).  After the lessons in swearing, slang and capitals, mostly sincere lines full of
# glad words and exclamation marks, the network read more sarcasm as joy: it saw the sarcasm, but the pleasant words
# carried the mood.  So: sarcastic lines with sincere twins in those same registers.
LESSON5 = (
    'You write training data for a tone classifier that must tell sarcasm from sincerity in everyday messages. Write {n} '
    'pairs of short messages (3 to 14 words) in the voice of {voice}, about {scene}. The way of writing for this set: '
    '{register}.\n'
    'In each pair:\n'
    'S is sarcastic: the words sound pleased, grateful or impressed; the writer is annoyed, let down or fed up.\n'
    'P is sincere and pleased: it keeps the opening of its S, changes as few words as it can, and means what it says. '
    'P is never a complaint.\n'
    'Every pair opens with a different word. No names of real people or brands, no emoji, no quotation marks. Work some '
    'of these words in: {seeds}.\n'
    'After each message give six scores from 0 to 9 for what the writer really feels: joy, calm, anger, sadness, fear, '
    'urgency.\n'
    'Format: number the lines 1 to {lines}; odd lines are S, even lines are P; nothing else:\n'
    '1. S|message|j c a s f u\n2. P|message|j c a s f u'
)
REGISTERS = ['chat style: lower case, no apostrophes, some chat slang (lol, omg, ugh, smh)',
             'one or two words in capitals for stress',
             'with a mild swear word (damn, hell, bloody, crap)',
             'short and deadpan: three to seven words',
             'opening with a one-word reaction (wow, great, cool, nice, lovely, brilliant, sure, amazing) and then the detail',
             'a reply in a chat, answering what someone just did or said',
             'with an exclamation mark',
             'plain full sentences, no stock openers']
# The gaps a probe of chat writing found last (3 December): worried questions read as plain, a feeling turned by
# "but" read by its first half, and emoticons (which the font now reads as one glyph each, READ_EMO in src/build.py).
WORRYQ = (
    'You write training data for a tone classifier that must hear worry in a question. Write {n} pairs of short '
    'questions (3 to 12 words) in the voice of {voice}, about {scene}.\n'
    'In each pair:\n'
    'A is a worried question: the writer is anxious or afraid of what the answer may be.\n'
    'B is a plain question that opens with the same one or two words as its A and only asks for a fact, with no feeling.\n'
    'Every pair opens differently. Plain everyday English, ordinary punctuation, no names of real people or brands, no '
    'emoji, no quotation marks.\n'
    'After each question give six scores from 0 to 9 for what the writer really feels: joy, calm, anger, sadness, fear, '
    'urgency. A plain question is 0 0 0 0 0 0.\n'
    'Format: number the lines 1 to {lines}; odd lines are A, even lines are B; nothing else:\n'
    '1. A|question|j c a s f u\n2. B|question|j c a s f u'
)
TURNBUT = (
    'You write training data for a tone classifier that must notice that what follows "but" usually carries the '
    'feeling. Write {n} pairs of short sentences (6 to 16 words) in the voice of {voice}, about {scene}.\n'
    'In each pair:\n'
    'A joins two parts with "but": the first part has one feeling, the second another, and the writer feels the second '
    'most.\n'
    'B uses the same two parts the other way round, joined by "but", so the writer feels the other one most.\n'
    'Mix the feelings (glad, calm, angry, sad, scared, urgent) across the pairs. Plain everyday English, ordinary '
    'punctuation, no names of real people or brands, no emoji, no quotation marks.\n'
    'After each sentence give six scores from 0 to 9 for what the writer really feels: joy, calm, anger, sadness, fear, '
    'urgency.\n'
    'Format: number the lines 1 to {lines}; odd lines are A, even lines are B; nothing else:\n'
    '1. A|sentence|j c a s f u\n2. B|sentence|j c a s f u'
)
EMOTI = (
    'You write training data for a tone classifier that must read emoticons. Write {n} different short messages (2 to '
    '14 words) in the voice of {voice}, about {scene}, typed the way people text. In this set the writer is: {mood}.\n'
    'Every message has an emoticon, chosen from these: {faces}. Now and then stretch a word the way people do (sooo, '
    'noooo, yesss). No names of real people or brands, no emoji, no quotation marks. Every message opens differently.\n'
    'After each message give six scores from 0 to 9 for what the writer really feels: joy, calm, anger, sadness, fear, '
    'urgency.\n'
    'Format: number the lines 1 to {n}; nothing else:\n'
    '1. message|j c a s f u'
)
FACES = ":)  :-)  :D  xD  :(  :'(  ;)  :P  :/  <3  </3  :O  >:(  -_-  ^^  T_T"
EMOTIS = ['glad', 'laughing', 'loving or affectionate', 'teasing a friend', 'sad', 'crying or hurt', 'annoyed', 'angry',
          'worried or scared', 'shocked', 'unsure or awkward', 'sarcastic: the emoticon or the words say the opposite of what is meant']
# The ninth round (4 December), for two readings the network is to give beside its seven tones: worry and contrast.
# A trial with the lessons above taught an output for worry to tell a worried question from its plain twin 70 times in
# 100, with 784 twins to learn from: what tells them apart is the word for the trouble (flood, lump, bounce), and the
# network had met too few of those.  So: more twins, over ten kinds of trouble, with words of the font's own worked in;
# worry said without a question; and lines with a "but" that turns nothing, so that contrast is not the word alone.
WORRYQ2 = (
    'You write training data for a tone classifier that must hear worry in a question. Write {n} pairs of short '
    'questions (3 to 12 words) in the voice of {voice}. The worry in this set: {worry}. Style: {style}.\n'
    'In each pair:\n'
    'A is a worried question: the writer is anxious or afraid of what the answer may be. Most have no word for fear in '
    'them: the thing asked about carries the worry.\n'
    'B is a plain question that opens with the same one or two words as its A and only asks for a fact, with no feeling.\n'
    'Every pair opens differently. Plain everyday English, no names of real people or brands, no emoji, no quotation '
    'marks. Work some of these words in: {seeds}.\n'
    'After each question give six scores from 0 to 9 for what the writer really feels: joy, calm, anger, sadness, fear, '
    'urgency. A plain question is 0 0 0 0 0 0.\n'
    'Format: number the lines 1 to {lines}; odd lines are A, even lines are B; nothing else:\n'
    '1. A|question|j c a s f u\n2. B|question|j c a s f u'
)
WORRYS = (
    'You write training data for a tone classifier that must hear worry said without a question. Write {n} pairs of '
    'short lines (4 to 14 words) in the voice of {voice}. The worry in this set: {worry}. Style: {style}.\n'
    'In each pair:\n'
    'A: the writer is worried, uneasy or dreading something that may happen or may be true. No question mark. Only a '
    'few may use the words worried, anxious, scared, afraid or nervous: let what is said carry it (she should have '
    'landed two hours ago; I keep checking my phone).\n'
    'B is a plain line that opens with the same one or two words as its A and only states a fact or a plan, with no feeling.\n'
    'Every pair opens differently. Plain everyday English, no names of real people or brands, no emoji, no quotation '
    'marks. Work some of these words in: {seeds}.\n'
    'After each line give six scores from 0 to 9 for what the writer really feels: joy, calm, anger, sadness, fear, '
    'urgency. A plain line is 0 0 0 0 0 0.\n'
    'Format: number the lines 1 to {lines}; odd lines are A, even lines are B; nothing else:\n'
    '1. A|line|j c a s f u\n2. B|line|j c a s f u'
)
MIXED = (
    'You write training data for a tone classifier that must notice when one line holds two opposed feelings. Write {n} '
    'pairs of short sentences (6 to 16 words) in the voice of {voice}, about {scene}. Style: {style}.\n'
    'In each pair:\n'
    'A has two parts with opposed feelings, one pleasant and one unpleasant (glad and sad, relieved and scared, proud '
    'and angry, fond and fed up), joined by {joiner}. The writer feels both, and the part after the turn most.\n'
    'B opens with the same two or three words as its A and has the same joining word, but holds one feeling only, or '
    'none: its two parts agree, or the word only leaves something out, corrects or compares (everyone but one; not red '
    'but blue; cheaper but out of stock, said as a plain fact).\n'
    'Mix the feelings across the pairs. Plain everyday English, no names of real people or brands, no emoji, no '
    'quotation marks.\n'
    'After each sentence give six scores from 0 to 9 for what the writer really feels: joy, calm, anger, sadness, fear, '
    'urgency.\n'
    'Format: number the lines 1 to {lines}; odd lines are A, even lines are B; nothing else:\n'
    '1. A|sentence|j c a s f u\n2. B|sentence|j c a s f u'
)
WORRIES = ['health: a symptom, a test result, an appointment', 'money: rent, a bill, a debt, a job that may go',
           'someone who is late, silent or missing', 'a mistake that may be found out',
           'whether somebody is angry with the writer, or about to leave', 'safety: a noise, a smell, a storm, a road, a stranger',
           'a child, a parent or a pet who may be unwell', 'an exam, an interview, a deadline, a result that is due',
           'what may go wrong with a plan, a journey or a move', 'a thing that may be broken, lost or stolen']
JOINERS = ['the word but', 'the word though', 'the word although, at the start of the sentence or in the middle',
           'but, though or although, a mix across the pairs']
STYLES9 = ['typed fast in a chat: lower case, little punctuation, now and then a missing apostrophe',
           'plain sentences with ordinary capitals and punctuation']
# The tenth round (7 December), asked for by a line typed into the website: "This is a test, why is this showing up as
# anger? I love you!" read as anger, 73 out of 100, and both teachers call it glad.  Three things were wrong, and each
# gets twins: the word anger counted as anger though it was only named; a question that opens with why counted as a
# complaint; and warmth after a question could not turn the line, and read as sarcasm.
NAMED = (
    'You write training data for a tone classifier that must tell a feeling that is felt from a feeling that is only '
    'named. Write {n} pairs of short lines (4 to 14 words) in the voice of {voice}. Style: {style}.\n'
    'In each pair:\n'
    'A: the writer feels something and says so with a word for the feeling. The words for this set are for {words}; '
    'use several of them across the pairs.\n'
    'B uses the same feeling word as its A, but the writer feels nothing: the word is only named. In this set the '
    'word is named as {naming}.\n'
    'Every pair is about something different. Plain everyday English, no names of real people or brands, no emoji, no '
    'quotation marks.\n'
    'After each line give six scores from 0 to 9 for what the writer really feels: joy, calm, anger, sadness, fear, '
    'urgency. A B line is 0 0 0 0 0 0.\n'
    'Format: number the lines 1 to {lines}; odd lines are A, even lines are B; nothing else:\n'
    '1. A|line|j c a s f u\n2. B|line|j c a s f u'
)
PLAINQ = (
    'You write training data for a tone classifier that wrongly hears a complaint in every question that opens with '
    'why. Write {n} pairs of short questions (3 to 12 words) in the voice of {voice}. They are asked by {asker}. '
    'Style: {style}.\n'
    'In each pair:\n'
    'A is a complaint put as a question: the writer is annoyed or fed up, and what is asked about shows it (why is '
    'this so slow, why does nobody ever listen, is this a joke).\n'
    'B opens with the same two or three words as its A and is a plain or curious question: the writer only wants to '
    'know and is not annoyed at all (why is this blue, why does the letter lean, is this the new one).\n'
    'Open the pairs with these, mixed: {openers}. Every pair asks about something different. Plain everyday English, '
    'no names of real people or brands, no emoji, no quotation marks.\n'
    'After each question give six scores from 0 to 9 for what the writer really feels: joy, calm, anger, sadness, '
    'fear, urgency. A B question is 0 0 0 0 0 0.\n'
    'Format: number the lines 1 to {lines}; odd lines are A, even lines are B; nothing else:\n'
    '1. A|question|j c a s f u\n2. B|question|j c a s f u'
)
WARMTURN = (             # (worded as LESSON5 is: told that the classifier gets such lines wrong, the larger model would not write them)
    'You write training data for a tone classifier that must tell sarcasm from sincerity in everyday messages of two '
    'short sentences. Write {n} pairs of short messages (5 to 16 words) in the voice of {voice}, about {scene}. '
    'Style: {style}.\n'
    'In each pair:\n'
    'P is sincere and pleased. Its first sentence is {first}. Its second sentence is warm and means what it says: '
    'love, thanks, praise or delight. P is never a complaint.\n'
    'S is sarcastic. It opens with the same two or three words as its P, but its first sentence is a complaint, and '
    'its second sounds pleased, grateful or impressed while the writer is annoyed, let down or fed up.\n'
    'Every pair is about something different. No names of real people or brands, no emoji, no quotation marks.\n'
    'After each message give six scores from 0 to 9 for what the writer really feels: joy, calm, anger, sadness, fear, '
    'urgency.\n'
    'Format: number the lines 1 to {lines}; odd lines are P, even lines are S; nothing else:\n'
    '1. P|message|j c a s f u\n2. S|message|j c a s f u'
)
# After the first training with these, the owner's own line still read as anger in two starts of six, and warmth after a
# question was found 71 times in 100: such lines are written to the page about the page (a test, a question about what
# it shows, then something kind), and few lessons were.  TRYING is WARMTURN for that one scene.
TRYING = (
    'You write training data for a tone classifier that must tell sarcasm from sincerity in what people type into a '
    'web page that shows the tone of their writing as they type. Write {n} pairs of short messages (6 to 18 words) '
    'in the voice of {voice}. Style: {style}.\n'
    'In each pair:\n'
    'P is sincere and pleased. It opens with {first}; the writer is curious and not annoyed. Then comes a short '
    'sentence that is warm and means what it says: love, thanks, praise or delight, for the reader or for the page.\n'
    'S is sarcastic. It opens with the same two or three words as its P, but goes on to a complaint about something '
    'that went wrong, and then sounds pleased, grateful or impressed while the writer is annoyed or fed up.\n'
    'Every pair is different. No names of real people or brands, no emoji, no quotation marks.\n'
    'After each message give six scores from 0 to 9 for what the writer really feels: joy, calm, anger, sadness, fear, '
    'urgency.\n'
    'Format: number the lines 1 to {lines}; odd lines are P, even lines are S; nothing else:\n'
    '1. P|message|j c a s f u\n2. S|message|j c a s f u'
)
# TRYING gives every such opening a sarcastic twin, so half of what is typed to the page about the page would be mock
# praise, and it is not.  TRYKIND has no twin (as the warm messages of the third round had none): the opening alone,
# which is plain, and an opening with something kind after it, which is meant.
TRYKIND = (
    'You write training data for a tone classifier. The messages are what people type into a web page that shows the '
    'tone of their writing as they type. Write {n} pairs of short messages (4 to 18 words) in the voice of {voice}. '
    'Style: {style}.\n'
    'Nobody in this set is annoyed, and nothing in it is sarcastic.\n'
    'In each pair:\n'
    'A is {first}, and nothing more. The writer is only curious or trying the page out, and feels nothing much.\n'
    'B is a new opening of the same kind, and then a short sentence that is warm and means what it says: love, '
    'thanks, praise or delight, for the reader or for the page.\n'
    'Every message is different. No names of real people or brands, no emoji, no quotation marks.\n'
    'After each message give six scores from 0 to 9 for what the writer really feels: joy, calm, anger, sadness, fear, '
    'urgency. An A line is 0 0 0 0 0 0.\n'
    'Format: number the lines 1 to {lines}; odd lines are A, even lines are B; nothing else:\n'
    '1. A|message|j c a s f u\n2. B|message|j c a s f u'
)
TRIES = ['a remark that this is only a test or a first try (this is a test. / just testing. / trying this out, / testing one two three.)',
         'a question about why the page shows the line as some feeling, which names the feeling (why is this showing up as sad? / why does '
         'it say angry? / how come it reads as fear?)',
         'a remark that this is a test and then a question about what the page shows (this is a test, why is it showing anger? / just '
         'trying it, why did it go red?)',
         'a plain question about how the page works or what a colour, a bar, a number or a word on it means',
         'a hello to see whether the page is on (hello, is this thing on? / is this working?)',
         'any of these, mixed: a remark that it is a test, a question about a feeling the page shows, a question about how it works']
FEELINGS = ['anger (angry, anger, furious, mad, annoyed, rage, hate, livid)',
            'sadness (sad, sadness, unhappy, miserable, grief, lonely, heartbroken)',
            'fear and worry (scared, afraid, fear, worried, anxious, nervous, terrified, panic)',
            'joy (happy, joy, glad, excited, love, delighted, thrilled)',
            'calm, hurry and sarcasm (calm, relaxed, peaceful, urgent, hurry, emergency, sarcasm, sarcastic)',
            'every feeling, mixed (angry, sad, scared, happy, calm, urgent, furious, worried, joy, anger, fear, hate, love)']
NAMINGS = ['what a screen, an app, a meter or a tool shows or says (it shows up as anger; the bar says sad; it marked my '
           'line as urgent; why does it say fear here?); many of these B lines are questions',
           'the word itself: how it is spelled, what it means, how it is said in another language, a word typed as a '
           'test, a word on a list',
           'a label, a setting, a button, a colour in a key, a column of a chart, an emoji or a sticker',
           'the title or the subject of a song, a film, a book, a chapter, a lesson, a talk or a study',
           'any of these, mixed: something a screen shows, the word itself, a label or a setting, a title or a subject']
OPENERS = ['why is this, why is the, why is it, why are', 'why does it, why does this, why do, why did',
           'why would, why was, why were, how come', 'is this, is it, is that, are these',
           'what is this, what is that, how does, how is it']
ASKERS = ['somebody looking at a screen: an app, a page, a font, a setting, a button', 'somebody with a thing just bought, unwrapped or borrowed',
          'a child asking how the world works', 'a newcomer at work asking how things are done', 'somebody playing a game, a puzzle or a sport',
          'somebody reading a map, a timetable or a form', 'somebody cooking from a recipe', 'somebody in a garden, with an animal or out in the weather',
          'a friend in a chat, about anything at all']
FIRSTS = ['a plain or curious question about a thing the reader made, found, sent or showed',
          'a question that opens with why, about something that is odd and not bad at all',
          'a plain remark that the writer is just trying something out (just testing. / trying the new keyboard. / first message from the new phone.)',
          'a question about whether something is on, live, new, ready or meant to be so',
          'a question about what a screen shows, which may name a feeling (why does it say angry? / it shows up as sad.)',
          'any plain question or plain remark']
# The eleventh round (15 December).  The tenth taught mock praise after a complaint, and praise that is meant paid for it:
# the openings themselves ("lovely", "great", "how kind", "top marks") came to count as sarcasm, whatever followed, and
# "Lovely weather for a picnic, bring a blanket." read as sarcasm.  Every sincere twin so far had a sarcastic one beside
# it, so such an opening was mock praise half of the time; in what people write it is meant far more often.  PRAISE has
# no twin.  PRAISEX has, so that what follows the opening goes on deciding.  NAMEQ is for a question that names the
# feeling a page shows, with nothing after it.
PRAISE = (
    'You write training data for a tone classifier. Write {n} pairs of short everyday messages (5 to 15 words) in the '
    'voice of {voice}. Style: {style}.\n'
    'Everybody in this set is pleased, and nothing in it is sarcastic, annoyed or a complaint.\n'
    'Openings for this set: {openers}. Every message begins with one of them; use them all across the set.\n'
    'In each pair:\n'
    'A begins with an opening and then says, plainly and without more praise, the good thing that happened: {good}.\n'
    'B begins with an opening and is a pleasant remark about {thing}, then a small plan, an offer or an invitation in '
    'plain words.\n'
    'The second half of a message holds no word of feeling: it is the plain fact or the plain plan. Words you may draw '
    'on: {seeds}. Every message is about something different. No names of real people or brands, no emoji, no quotation '
    'marks.\n'
    'After each message give six scores from 0 to 9 for what the writer really feels: joy, calm, anger, sadness, fear, '
    'urgency.\n'
    'Format: number the lines 1 to {lines}; odd lines are A, even lines are B; nothing else:\n'
    '1. A|message|j c a s f u\n2. B|message|j c a s f u'
)
PRAISEX = (
    'You write training data for a tone classifier that must tell sarcasm from sincerity in everyday messages. Write '
    '{n} pairs of short messages (5 to 15 words) in the voice of {voice}, about {scene}. Style: {style}.\n'
    'Openings for this set: {openers}. Both messages of a pair begin with the same opening.\n'
    'In each pair:\n'
    'P is sincere. After the opening it says plainly the good thing that happened: {good}.\n'
    'S is sarcastic. After the opening it says plainly the bad thing that happened, about the same subject; the writer '
    'is annoyed, let down or fed up.\n'
    'Only the plain facts after the opening tell the two apart. No names of real people or brands, no emoji, no '
    'quotation marks.\n'
    'After each message give six scores from 0 to 9 for what the writer really feels: joy, calm, anger, sadness, fear, '
    'urgency.\n'
    'Format: number the lines 1 to {lines}; odd lines are P, even lines are S; nothing else:\n'
    '1. P|message|j c a s f u\n2. S|message|j c a s f u'
)
NAMEQ = (
    'You write training data for a tone classifier. Write {n} pairs of short questions (4 to 14 words) in the voice of '
    '{voice}. Style: {style}.\n'
    'In each pair:\n'
    'A is a plain question about what a page, an app or a meter shows for a line of writing, and it names the feeling '
    'shown: {words}. The writer is only curious and feels nothing. Put it in many ways (is showing up as, comes up as, '
    'is marked as, reads as, says, shows, picked, turned red for, counts as), nothing kind and nothing cross in it.\n'
    'B is a question that begins with the same two words as its A, put to a person, about everyday life and never about '
    'a page or a feeling shown; the writer is angry with that person or fed up, and it shows.\n'
    'The questions of this set begin with: {openers}.\n'
    'Every pair is different. No names of real people or brands, no emoji, no quotation marks.\n'
    'After each question give six scores from 0 to 9 for what the writer really feels: joy, calm, anger, sadness, fear, '
    'urgency. An A line is 0 0 0 0 0 0.\n'
    'Format: number the lines 1 to {lines}; odd lines are A, even lines are B; nothing else:\n'
    '1. A|question|j c a s f u\n2. B|question|j c a s f u'
)
NAMEQS = ['why is this, why is it, why is that, why is my', 'why does it, why did it, why does this, why did that',
          'how come, why would, why was, why is the', 'is this, does it, what makes it, what does it']
# The first 962 lines of PRAISE brought praise called sarcastic by mistake from 20 in 100 to 16, and counting them twice
# or four times only to 15: what was short was not weight but words.  Sarcastic lessons are full of late trains, long
# waits and broken taps, so those words had come to count as sarcasm too.  LUCKY is the same prompt (letter l) with such
# a thing going well for once, and more of "oh" and "wow", which were sarcastic in three lines of four.  SHORTP is the
# praise people type most, a few words long (letter w).
SHORTP = (
    'You write training data for a tone classifier. Write {n} pairs of very short chat messages (2 to 7 words) in the '
    'voice of {voice}. Style: {style}.\n'
    'Everybody in this set is pleased, and nothing in it is sarcastic, annoyed or a complaint.\n'
    'Openings for this set: {openers}. Every message begins with one of them; use them all across the set.\n'
    'In each pair:\n'
    'A is praise, thanks or delight that is meant, about something the reader did, made, sent or said.\n'
    'B is a pleased reply that begins with an opening and then says in plain words what happens next.\n'
    'Every message is different. No names of real people or brands, no emoji, no quotation marks.\n'
    'After each message give six scores from 0 to 9 for what the writer really feels: joy, calm, anger, sadness, fear, '
    'urgency.\n'
    'Format: number the lines 1 to {lines}; odd lines are A, even lines are B; nothing else:\n'
    '1. A|message|j c a s f u\n2. B|message|j c a s f u'
)
LUCKIES = ['oh good, oh great, oh nice, oh wow, oh lovely, oh perfect, oh brilliant',
           'wow, wow nice, wow great, wow lovely, amazing, incredible',
           'great, great job, great work, great service, great timing, great idea',
           'lovely, how lovely, nice one, nice work, nice of, how nice',
           'how kind of, how thoughtful of, how clever of, how helpful, so helpful, so kind of',
           'super, brilliant, fantastic, wonderful, excellent, superb, perfect',
           'top marks to, well done to, hats off to, full marks to, bravo, good on',
           'thanks for, thanks so much for, thank you for, much appreciated, just what I needed, just what I wanted']
LUCKS = ['a train, a bus, a flight or a lift was on time, early or empty', 'a wait, a queue, a call or a form was short and easy',
         'a tap, a boiler, a roof, a gate or a lock was mended and stays mended', 'a parcel, a refund, a bill or a delivery was right the first time',
         'a meeting was cancelled, ended early or was useful', 'a printer, a phone, a password, a laptop or the wifi worked at once',
         'a landlord, a neighbour, a driver, a plumber, a boss or a clerk did more than they had to', 'food came hot, a table was free, a shop was open late']
STYLES11 = STYLES9 + ['plain sentences, about a third of them ending in an exclamation mark']
PRAISES = ['great, great job, great idea, great news, great timing, great spot for, great day for',
           'lovely, how lovely, lovely of you to, lovely weather for, lovely evening, what a lovely',
           'so nice of, how kind of, so kind of, how thoughtful of, how generous of, nice of',
           'thanks for, thank you for, thanks so much for, many thanks for, much appreciated',
           'perfect, perfect timing, perfect weather for, oh perfect, just what I needed, just what I wanted',
           'wow, amazing, fantastic, brilliant, excellent, wonderful, superb, super',
           'well done, nice work, good job, top marks to, bravo, hats off to, congratulations, good thinking',
           'oh good, oh great, oh nice, oh wonderful, oh lovely, so glad, really glad',
           'I love how, I just love, love it when, so happy, what a treat, such a treat, what a day, what a relief, what a pleasure']
GOODS = ['something arrived early or on time, was found, kept or saved for the writer',
         'somebody mended, cleaned, carried, cooked or built something, and it works',
         'a person waited, helped, lent, drove, wrote back or remembered',
         'a result, a booking, a match, a lesson or a visit went well',
         'a small thing at home, in the garden, in the street or at work is as it should be']
THINGS = ['the weather, the light or the season', 'a place, a view, a table or a seat', 'food or drink', 'an evening, a morning or a weekend',
          'a walk, a swim, a game, a film or a song']
# Lines in capitals.  The font read a word in capitals as capitals and not as the word ("I AM SO HAPPY" was nothing);
# it now reads the word, and one weight for shouting, which these lessons teach: people shout for joy as well as in anger.
CAPS = (
    'You write training data for a tone classifier that must read messages typed in capital letters. Write {n} different '
    'short messages (2 to 14 words) in the voice of {voice}, about {scene}. In this set the writer is: {mood}.\n'
    'Type about two thirds of the messages wholly in capitals and the rest with only one to three words in capitals for '
    'stress. No names of real people or brands, no emoji, no quotation marks. Every message opens differently.\n'
    'After each message give six scores from 0 to 9 for what the writer really feels: joy, calm, anger, sadness, fear, '
    'urgency. A plain message is 0 0 0 0 0 0.\n'
    'Format: number the lines 1 to {n}; nothing else:\n'
    '1. message|j c a s f u'
)
CAPSES = ['overjoyed, shouting for joy', 'excited about news', 'furious and shouting', 'fed up, shouting at a thing that broke',
          'in a panic, asking for help now', 'scared', 'grieving or heartbroken', 'urgent: a deadline or a warning',
          'calm, with capitals only for an acronym or a title', 'sarcastic, with one word in capitals', 'grateful, shouting thanks',
          'plain: a notice or a heading in capitals with no feeling']
# A second pass of swearing lessons, all hostile.  The first pass was half friendly, and every line of it that ended in
# an exclamation mark was glad, so the network took "what the hell" and "you bitch!" for joy.
HOSTILE = ['angry at a person, insulting them to their face, often ending with an exclamation mark',
           'an angry question at someone: what the hell, what the fuck, who the hell, why the hell',
           'yelling at someone who wronged them, with an insult (you idiot, you bitch, you bastard, screw you)',
           'fed up and furious, swearing with exclamation marks',
           'a heated argument in a chat, insults both ways',
           'furious at a stranger: a driver, a neighbour, a caller, a seller']
# a line of KIND's reply; with a mark (K|) or without one, as the writer pleases
KLINE = re.compile(r"^(?:\d+[.)]\s*)?(?:K\s*\|\s*)?(.{5,140}?)\s*\|\s*(\d)\s+(\d)\s+(\d)\s+(\d)\s+(\d)\s+(\d)\s*$")
KINDS = {'S': 's', 'P': 'p', 'A': 'm', 'B': 'm', 'G': 'g', 'K': 'k', 'W': 'w', 'C': 'c', 'U': 'u'}   # the writer's mark -> the kind kept in the third column
PAIR = re.compile(r"^(?:\d+[.)]\s*)?([SPABGK])\s*\|\s*(.{8,180}?)\s*\|\s*(\d)\s+(\d)\s+(\d)\s+(\d)\s+(\d)\s+(\d)\s*$")
SCORE = (
    'Score each sentence for what the writer feels. Some are meant as written and some are sarcastic, in no '
    'particular order: judge each one on its own. Six scores '
    'from 0 to 9, in this order: joy, calm, anger, sadness, fear, urgency. One line per sentence, nothing else: its number, '
    'a full stop, then the six digits with spaces between them. A glad sentence has a high first digit; an annoyed one '
    'a high third digit.\n\nThe sentences:\n{lines}'
)
SCORED = re.compile(r"^(\d+)[.)]\s*(?:.*\D)?(\d)\D+(\d)\D+(\d)\D+(\d)\D+(\d)\D+(\d)\D*$")     # the last six digits of the line
LINE = re.compile(r"^(?:\d+[.)]\s*)?(.{8,120}?)\s*\|\s*(\d)\s+(\d)\s+(\d)\s+(\d)\s+(\d)\s+(\d)\s*$")
TYPED = re.compile(r"^[A-Za-z0-9 .,!?'\-:;()*<>^_/=\u2019\u2026]+$")     # (<>^_/=: for emoticons)
spent = {'in': 0, 'out': 0, 'third in': 0, 'third out': 0}
lock = threading.Lock()


def post(url, payload, timeout):
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), method='POST', headers={
        'Authorization': 'Bearer ' + KEY, 'Content-Type': 'application/json', 'User-Agent': 'hunch-build'})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.load(resp)


def write_batch(prompt):
    """One request to the larger model: a list of (sentence, six scores)."""
    # reasoning off: left on, the model spends the whole reply budget thinking about the quotas
    data = post(ANSWER_URL, {'model': ANSWER_MODEL, 'max_tokens': 4500, 'temperature': 1.0,
                             'reasoning': {'enabled': False},
                             'messages': [{'role': 'user', 'content': prompt}]}, 180)
    usage = data.get('usage', {})
    with lock:
        spent['in'] += usage.get('prompt_tokens', 0)
        spent['out'] += usage.get('completion_tokens', 0)
    out = []
    for row in data['choices'][0]['message']['content'].split('\n'):
        m = LINE.match(row.strip())
        if m and TYPED.match(m.group(1)) and 3 <= len(m.group(1).split()) <= 16:
            out.append((m.group(1).strip(), [int(d) for d in m.groups()[1:]]))
    return out


def gather(path, prompts, workers=12):
    """Run the prompts, keep sentences not seen before, append them to `path` as they arrive."""
    seen = set()
    if os.path.exists(path):
        seen = {row.split('\t')[0].lower() for row in open(path, encoding='utf-8')}
    start, t0 = len(seen), time.time()

    def one(prompt):
        for attempt in range(3):
            try:
                rows = write_batch(prompt)
                break
            except Exception as err:                    # a refused or cut-off request: try again, then give up
                rows = []
                time.sleep(2 + 3 * attempt)
        with lock:
            with open(path, 'a', encoding='utf-8') as fh:
                for text, scores in rows:
                    if text.lower() not in seen:
                        seen.add(text.lower())
                        fh.write('%s\t%s\n' % (text, ' '.join(map(str, scores))))
        return len(rows)

    with ThreadPoolExecutor(workers) as pool:
        for i, n in enumerate(pool.map(one, prompts), 1):
            if i % 20 == 0 or i == len(prompts):
                print('%d/%d requests, %d sentences, %ds' % (i, len(prompts), len(seen), time.time() - t0), flush=True)
    return len(seen) - start


def vocabulary():
    words = []
    for fn in sorted(glob.glob(os.path.join(ROOT, 'data', 'words_*.txt'))):
        words += open(fn).read().split()
    moods = [w for row in open(os.path.join(ROOT, 'data', 'moods.txt')) for w in row.split()[1:]]
    return list(dict.fromkeys(words + moods))


def write(calls):
    rng = random.Random(len(glob.glob(os.path.join(NET, '*'))) + calls)
    words = vocabulary()
    rng.shuffle(words)
    prompts = []
    for i in range(calls):
        seeds = [words[(i * 14 + k) % len(words)] for k in range(14)]
        prompts.append(RULES.format(n=PER_CALL, scene=rng.choice(SCENES), seeds=', '.join(seeds)))
    added = gather(os.path.join(NET, "sentences.tsv"), prompts, workers=20)
    print('added %d sentences' % added)


def ask(prompt, tokens=4500, heat=1.0, model=ANSWER_MODEL):
    """One request to the larger model -> the lines of its reply."""
    data = post(ANSWER_URL, {'model': model, 'max_tokens': tokens, 'temperature': heat, 'reasoning': {'enabled': False},
                             'messages': [{'role': 'user', 'content': prompt}]}, 180)
    usage = data.get('usage', {})
    with lock:
        spent['in' if model == ANSWER_MODEL else 'third in'] += usage.get('prompt_tokens', 0)
        spent['out' if model == ANSWER_MODEL else 'third out'] += usage.get('completion_tokens', 0)
    return [row.strip() for row in data['choices'][0]['message']['content'].split('\n')]


def bag(text):
    return frozenset(re.findall(r"[a-z']+", text.lower()))


def lessons(calls, second=False, plain=False, third=False, kindly=False, swear=False, hostile=False, slang=False, caps=False, fourth=False, gaps=False, ninth=False, tenth=False, eleventh=False, only='nqt'):
    """Sarcastic sentences with sincere twins.  Nothing that is in, or close to, a set kept for measuring is kept.
    third: the third round (twins for every mood, warm messages, new sarcasm), in data/net/lessons-train3.tsv.
    kindly: warm messages with no twin, in the same file.  swear: swearing and insults in every mood, in
    data/net/swearing-train.tsv (kind w)."""
    path = os.path.join(NET, 'lessons-train8.tsv' if eleventh else 'lessons-train7.tsv' if tenth else 'lessons-train6.tsv' if ninth else 'lessons-train5.tsv' if gaps else 'sarcasm-train4.tsv' if fourth else 'caps-train.tsv' if caps else 'slang-train.tsv' if slang else 'swearing-train.tsv' if swear else 'lessons-train3.tsv' if third or kindly
                        else 'sarcasm-train2.tsv' if second else 'sarcasm-train.tsv')
    seen = set()
    for name in ('sentences.tsv', 'sarcasm.tsv', 'sarcasm-train.tsv', 'sarcasm-train2.tsv', 'lessons-train3.tsv', 'swearing-train.tsv', 'slang-train.tsv', 'caps-train.tsv', 'sarcasm-train4.tsv', 'lessons-train5.tsv', 'lessons-train6.tsv', 'lessons-train7.tsv', 'lessons-train8.tsv'):
        if os.path.exists(os.path.join(NET, name)):
            seen |= {row.split('\t')[0].lower() for row in open(os.path.join(NET, name), encoding='utf-8')}
    kept_apart = [bag(row.split('\t')[0]) for row in open(os.path.join(NET, 'sarcasm.tsv'), encoding='utf-8')]
    for name in ('probe.txt', 'probe2.txt', 'probe3.txt', 'probe4.txt', 'probe5.txt', 'probe6.txt', 'probe7.txt', 'probe8.txt', 'probe9.txt', 'probe10.txt'):
        if os.path.exists(os.path.join(NET, name)):
            kept_apart += [bag(row.split('\t')[1]) for row in open(os.path.join(NET, name), encoding='utf-8')
                           if '\t' in row and not row.startswith('#')]
    rng = random.Random(calls + 1000 * second + 5000 * plain + 9000 * third + 13000 * kindly + 17000 * swear + 21000 * hostile + 25000 * slang + 29000 * caps + 33000 * fourth + 37000 * gaps + 41000 * ninth + 45000 * tenth + 49000 * (only != 'nqt') + 53000 * eleventh)
    words = vocabulary()
    rng.shuffle(words)

    def seeds(i):
        return ', '.join(words[(i * 8 + k) % len(words)] for k in range(8))
    if eleventh:             # praise that is meant, with no twin (pp) and with a mock one (pp, px); a question that names the
        prompts = []         # feeling a page shows, and an angry one that opens the same (aq, cq)
        for i in range(calls):
            kind, j, voice, style = only[i % len(only)], i // len(only), rng.choice(VOICES), rng.choice(STYLES9)
            if kind == 'p':
                prompts.append((PRAISE.format(n=PER_CALL // 2, lines=PER_CALL, voice=voice, style=style, openers=PRAISES[j % len(PRAISES)],
                                              good=GOODS[j % len(GOODS)], thing=THINGS[(j + j // 5) % len(THINGS)], seeds=seeds(i)), {'A': 'pp', 'B': 'pp'}))
            elif kind == 'l':                                            # (l: the same, a daily nuisance that went well)
                prompts.append((PRAISE.format(n=PER_CALL // 2, lines=PER_CALL, voice=voice, style=STYLES11[j % len(STYLES11)], openers=LUCKIES[j % len(LUCKIES)],
                                              good=LUCKS[(j + j // 8) % len(LUCKS)], thing=THINGS[(j + j // 5) % len(THINGS)], seeds=seeds(i)), {'A': 'pp', 'B': 'pp'}))
            elif kind == 'w':                                            # (w: praise of a few words)
                prompts.append((SHORTP.format(n=PER_CALL // 2, lines=PER_CALL, voice=voice, style=STYLES11[j % len(STYLES11)],
                                              openers=LUCKIES[j % len(LUCKIES)]), {'A': 'pp', 'B': 'pp'}))
            elif kind == 'x':
                prompts.append((PRAISEX.format(n=PER_CALL // 2, lines=PER_CALL, voice=voice, style=style, scene=rng.choice(SCENES),
                                               openers=PRAISES[j % len(PRAISES)], good=GOODS[(j + 2) % len(GOODS)]), {'P': 'pp', 'S': 'px'}))
            else:
                prompts.append((NAMEQ.format(n=PER_CALL // 2, lines=PER_CALL, voice=voice, style=style,
                                             words=FEELINGS[j % len(FEELINGS)], openers=NAMEQS[j % len(NAMEQS)]), {'A': 'aq', 'B': 'cq'}))
    elif tenth:              # a third each: a feeling felt and the same word only named (nf, nn); a complaint put as a
        prompts = []         # question and a plain one that opens the same (cq, aq); warmth after a question, and mock
        for i in range(calls):                                           # praise after a complaint (tw, tx)
            kind, voice, style = only[i % len(only)], rng.choice(VOICES), rng.choice(STYLES9)
            if kind in 'nr':                                             # (r: named as what a screen shows, every time)
                prompts.append((NAMED.format(n=PER_CALL // 2, lines=PER_CALL, voice=voice, style=style, words=FEELINGS[(i // len(only)) % len(FEELINGS)],
                                             naming=NAMINGS[0 if kind == 'r' else (i // len(only)) % len(NAMINGS)]), {'A': 'nf', 'B': 'nn'}))
            elif kind == 'm':                                            # (m: typed into the page, about the page)
                prompts.append((TRYING.format(n=PER_CALL // 2, lines=PER_CALL, voice=voice, style=style,
                                              first=TRIES[(i // len(only)) % len(TRIES)]), {'P': 'tw', 'S': 'tx'}))
            elif kind == 'k':                                            # (k: the same, with no sarcastic twin)
                prompts.append((TRYKIND.format(n=PER_CALL // 2, lines=PER_CALL, voice=voice, style=style,
                                               first=TRIES[(i // len(only)) % len(TRIES)]), {'A': 'aq', 'B': 'tw'}))
            elif kind == 'q':
                prompts.append((PLAINQ.format(n=PER_CALL // 2, lines=PER_CALL, voice=voice, style=style, asker=ASKERS[(i // len(only)) % len(ASKERS)],
                                              openers=OPENERS[(i // len(only)) % len(OPENERS)]), {'A': 'cq', 'B': 'aq'}))
            else:
                prompts.append((WARMTURN.format(n=PER_CALL // 2, lines=PER_CALL, voice=voice, style=style, scene=rng.choice(SCENES),
                                                first=FIRSTS[(i // len(only)) % len(FIRSTS)]), {'P': 'tw', 'S': 'tx'}))
    elif ninth:              # of every six calls: three of worried questions, one of worry said plainly, two of contrast.
        prompts = []         # Each line keeps its own kind: the worried or mixed one of a pair, and its twin
        for i in range(calls):
            kind, voice, style = 'qxsqxq'[i % 6], rng.choice(VOICES), STYLES9[(i // 6) % len(STYLES9)]
            if kind == 'q':
                prompts.append((WORRYQ2.format(n=PER_CALL // 2, lines=PER_CALL, voice=voice, worry=WORRIES[(i // 2) % len(WORRIES)],
                                               style=style, seeds=seeds(i)), {'A': 'wq', 'B': 'pq'}))
            elif kind == 's':
                prompts.append((WORRYS.format(n=PER_CALL // 2, lines=PER_CALL, voice=voice, worry=WORRIES[(i // 6) % len(WORRIES)],
                                              style=style, seeds=seeds(i)), {'A': 'ws', 'B': 'ps'}))
            else:
                prompts.append((MIXED.format(n=PER_CALL // 2, lines=PER_CALL, voice=voice, scene=rng.choice(SCENES), style=style,
                                             joiner=JOINERS[(i // 3) % len(JOINERS)]), {'A': 'xb', 'B': 'ob'}))
    elif gaps:               # a third each: worried questions (q), feelings turned by but (b), emoticons (e)
        prompts = []
        for i in range(calls):
            kind, voice, scene = 'qbe'[i % 3], rng.choice(VOICES), rng.choice(SCENES)
            if kind == 'q':
                prompts.append((WORRYQ.format(n=PER_CALL // 2, lines=PER_CALL, voice=voice, scene=scene), 'q'))
            elif kind == 'b':
                prompts.append((TURNBUT.format(n=PER_CALL // 2, lines=PER_CALL, voice=voice, scene=scene), 'b'))
            else:
                prompts.append((EMOTI.format(n=PER_CALL // 2, voice=voice, scene=scene, mood=EMOTIS[(i // 3) % len(EMOTIS)],
                                             faces=FACES), 'e'))
    elif fourth:
        prompts = [LESSON5.format(n=PER_CALL // 2, lines=PER_CALL, voice=rng.choice(VOICES), scene=rng.choice(SCENES),
                                  register=REGISTERS[i % len(REGISTERS)], seeds=seeds(i)) for i in range(calls)]
    elif caps:
        prompts = [CAPS.format(n=PER_CALL // 2, voice=rng.choice(VOICES), scene=rng.choice(SCENES), mood=CAPSES[i % len(CAPSES)])
                   for i in range(calls)]
    elif slang:
        chat = [w for row in open(os.path.join(ROOT, 'data', 'slang.txt'), encoding='utf-8')
                if not row.startswith('#') for w in row.split()]
        prompts = [SLANG.format(n=PER_CALL // 2, voice=rng.choice(VOICES), scene=rng.choice(SCENES), mood=SLANGS[i % len(SLANGS)],
                                seeds=', '.join(rng.sample(chat, 8))) for i in range(calls)]
    elif swear:
        cursing = [w for row in open(os.path.join(ROOT, 'data', 'swearing.txt'), encoding='utf-8')
                   if not row.startswith('#') for w in row.split()]
        prompts = [SWEAR.format(n=PER_CALL // 2, voice=rng.choice(VOICES), scene=rng.choice(SCENES), mood=(HOSTILE if hostile else SWEARS)[i % len(HOSTILE if hostile else SWEARS)],
                                seeds=', '.join(rng.sample(cursing, 8))) for i in range(calls)]
    elif kindly:
        prompts = [KIND.format(n=PER_CALL, voice=rng.choice(VOICES), warmth=WARMTH[i % len(WARMTH)], seeds=seeds(i))
                   for i in range(calls)]
    elif third:              # about half the calls for the twins, a quarter each for warm messages and the new sarcasm
        a, b = calls // 2, calls // 4
        prompts = [TURN.format(n=PER_CALL // 2, lines=PER_CALL, scene=rng.choice(SCENES), voice=rng.choice(VOICES),
                               turn=TURNS[i % len(TURNS)], seeds=seeds(i)) for i in range(a)]
        prompts += [WARM.format(n=PER_CALL // 2, lines=PER_CALL, voice=rng.choice(VOICES), warmth=WARMTH[i % len(WARMTH)],
                                seeds=seeds(a + i)) for i in range(b)]
        prompts += [LESSON4.format(n=PER_CALL // 2, lines=PER_CALL, scene=rng.choice(SCENES), voice=rng.choice(VOICES),
                                   style=STYLES3[i % len(STYLES3)], seeds=seeds(a + b + i)) for i in range(calls - a - b)]
    elif plain:
        prompts = [LESSON3.format(n=PER_CALL // 2, lines=PER_CALL, scene=rng.choice(SCENES), voice=rng.choice(VOICES),
                                  seeds=seeds(i)) for i in range(calls)]
    elif second:
        prompts = [LESSON2.format(n=PER_CALL // 2, lines=PER_CALL, scene=rng.choice(SCENES), voice=rng.choice(VOICES),
                                  trouble=TROUBLES[i % len(TROUBLES)], seeds=seeds(i)) for i in range(calls)]
    else:
        prompts = [LESSON.format(n=PER_CALL // 2, lines=PER_CALL, scene=rng.choice(SCENES), style=STYLES[i % len(STYLES)],
                                 seeds=seeds(i)) for i in range(calls)]
    added, close, t0 = [0], [0], time.time()

    def one(prompt):
        rows, kind = [], None
        if isinstance(prompt, tuple):                     # (prompt, the kind every line of its reply is kept as)
            prompt, kind = prompt
        for attempt in range(3):
            try:
                rows = ask(prompt)
                break
            except Exception:
                time.sleep(2 + 3 * attempt)
        with lock:
            with open(path, 'a', encoding='utf-8') as fh:
                for row in rows:
                    if tenth or eleventh:                 # (a reply may give the scores as j7 c6 a0 s0 f0 u1)
                        head, bar, tail = row.rpartition('|')
                        row = head + bar + re.sub(r'[jcasfu](?=\d)', '', tail)
                    if kindly or swear or slang or caps or kind == 'e':   # the same groups as PAIR's: the mark, the line, six scores
                        k = KLINE.match(row)
                        mark = 'W' if swear else 'C' if slang else 'U' if caps else 'K'
                        m = k and re.match(r"([KWCU])\|(.*)\|(\d) (\d) (\d) (\d) (\d) (\d)$",
                                           '%s|%s|%s' % (mark, k.group(1), ' '.join(k.groups()[1:])))
                    else:
                        m = PAIR.match(row)
                    pairs = isinstance(kind, dict)        # the ninth round: a kind for each half of a pair
                    if not (m and TYPED.match(m.group(2)) and (2 if slang or caps or kind == 'e' else 3 if fourth or kind == 'q' or (pairs and not eleventh) else 4 if not pairs else 2)
                            <= len(m.group(2).split()) <= (20 if kind == 'b' or pairs else 16)):
                        continue
                    if pairs and m.group(1) not in kind:
                        continue
                    text, words_ = m.group(2).strip(), bag(m.group(2))
                    if text.lower() in seen:
                        continue
                    if any(len(words_ & other) >= 0.6 * len(words_ | other) for other in kept_apart):
                        close[0] += 1                      # too like a sentence kept for measuring
                        continue
                    seen.add(text.lower())
                    fh.write('%s\t%s\t%s\n' % (text, ' '.join(m.groups()[2:]), kind[m.group(1)] if pairs else kind or KINDS[m.group(1)]))
                    added[0] += 1

    with ThreadPoolExecutor(20) as pool:
        for i, _ in enumerate(pool.map(one, prompts), 1):
            if i % 20 == 0 or i == len(prompts):
                print('%d/%d requests, %d sentences, %ds' % (i, len(prompts), added[0], time.time() - t0), flush=True)
    print('added %d sentences; left out %d that were close to a sentence kept for measuring' % (added[0], close[0]))


def score(path):
    """Scores from the larger model for sentences it did not write."""
    rows = [row.rstrip('\n').split('\t') for row in open(path, encoding='utf-8') if '\t' in row and not row.startswith('#')]
    random.Random(1).shuffle(rows)                       # mixed, so that no request is all of one kind
    out = []
    for start in range(0, len(rows), 15):
        chunk = rows[start:start + 15]
        got = {}
        for attempt in range(4):                         # a reply may come back short: keep what it gave, ask again
            reply = ask(SCORE.format(lines='\n'.join('%d. %s' % (i + 1, text) for i, (_, text) in enumerate(chunk))), 1200, 0.0)
            got.update({int(m.group(1)): m.groups()[1:] for m in map(SCORED.match, reply) if m})
            if all(i + 1 in got for i in range(len(chunk))):
                break
        for i, (kind, text) in enumerate(chunk):
            if i + 1 in got:
                out.append('%s\t%s\t%s\n' % (text, ' '.join(got[i + 1]), kind))
    target = os.path.splitext(path)[0] + '.tsv'
    with open(target, 'w', encoding='utf-8') as fh:
        fh.writelines(out)
    print('scored %d of %d sentences -> %s' % (len(out), len(rows), os.path.relpath(target, ROOT)))


# ---- the second teacher (since 5.71): a reader who sees only the line -----------------------------------------------
# The writer of a line scored it knowing what it was for.  The same larger model reads every line again here, blind: with
# no word of its kind or its twin, among nine others drawn from all the files, and says in a few words what happened
# before it scores.  Where that reader and the writer disagree, a better one settles it (settle).
#
# The form of the reply matters more than the model does.  On the 594 lines written by hand that are not sealed, nine
# digits in a row heard 56 to 72 sarcastic lines in a hundred, the digits slipping out of their places; only the feelings
# that are there, each by name, hears 97, and leaves 85 sincere ones in a hundred alone; with the few words first, 97 and 91.
FEELINGS = ['joy', 'calm', 'anger', 'sadness', 'fear', 'urgency', 'sarcasm', 'worry', 'mixed']
BLIND = """Below are short messages. Each was typed by a different person in a different situation; they have nothing to do with one another. Read each one on its own, as a careful reader who sees only that line, and score what its writer feels or means. Judge what is meant, not the literal words.

Nine scores from 0 (not at all) to 9 (as strong as it gets), in this order:
1 joy: glad, grateful, proud, amused, fond
2 calm: at ease, relieved, content, soothing
3 anger: annoyed, fed up, hostile, resentful
4 sadness: sad, lonely, let down, sorry, grieving
5 fear: afraid, anxious, panicky
6 urgency: something must be done now or soon
7 sarcasm: the words say one thing, often pleasant, and the writer means the opposite, to mock or complain. 9 if it is surely sarcastic, 0 if it is surely meant as it stands, 5 if it could be either. Praise or thanks with nothing in the line to undercut it is meant.
8 worry: uneasy about something that may happen or may be true, or dreading an answer. A question can be worried with no word for fear in it.
9 mixed: two opposed feelings at once, one pleasant and one unpleasant. One feeling, or none, is 0, even with the word but.

A plain fact, a plain request or a plain question has none of them, also when it only names a feeling, as a word on a screen or in a title. A sarcastic line has little or no joy or calm: score the annoyance under it.

First ask yourself what happened to the writer. Pleasant words about something that went wrong, came late, broke or is a chore are sarcastic; pleasant words about something that did go well are meant.

Reply with one row for every message and nothing else: its number, a colon, in two to eight words what happened and what the writer thinks of it, a bar, then only the scores that are not 0, each as its word and its number; or the word none. For example:
1: bus came late, fed up | anger 6, sadness 3, sarcasm 9
2: got real help, thankful | joy 7, calm 3
3: asks for a fact | none

{lines}"""
ROW9 = re.compile(r'^(\d+)\s*[.:)]\s*(.+)$')
NAMED = re.compile(r'\b(joy|calm|anger|sad|fear|urgency|sarcasm|worry|mixed)\w*\s+(\d)\b')


def read_blind(chunk, model=ANSWER_MODEL):
    """The lines of one request, read blind -> {line: nine scores, 0-9}."""
    found = {}
    for attempt in range(5):                             # a reply may come back short: keep what it gave, ask again
        try:
            reply = ask(BLIND.replace('{lines}', '\n'.join('%d. %s' % (i + 1, t) for i, t in enumerate(chunk))), 200 + 60 * len(chunk), 0.0, model)
        except Exception:
            time.sleep(2 + 3 * attempt)
            continue
        for m in filter(None, map(ROW9.match, reply)):
            tail = m.group(2).lower().rsplit('|', 1)
            if len(tail) == 2 and 1 <= int(m.group(1)) <= len(chunk) and (NAMED.search(tail[1]) or 'none' in tail[1]):
                v = {w[:3]: int(n) for w, n in NAMED.findall(tail[1])}
                found.setdefault(chunk[int(m.group(1)) - 1], [v.get(f[:3], 0) for f in FEELINGS])
        if len(found) == len(chunk):
            break
    return found


def read_all(todo, path, per, model, workers=24):
    """Lines not yet in `path` read blind, in an order of their own, and added to it as they come -> {line: nine scores}."""
    got = {}
    if os.path.exists(path):
        for row in open(path, encoding='utf-8'):
            text, v = row.rstrip('\n').split('\t')
            got[text] = [int(d) for d in v.split()]
    left = [t for t in todo if t not in got]
    random.Random(1).shuffle(left)                       # a line's neighbours come from anywhere, and twins are kept apart
    t0 = time.time()

    def one(start):
        found = read_blind(left[start:start + per], model)
        with lock:
            got.update(found)
            with open(path, 'a', encoding='utf-8') as fh:
                fh.writelines('%s\t%s\n' % (text, ' '.join(map(str, v))) for text, v in found.items())

    with ThreadPoolExecutor(workers) as pool:
        for i, _ in enumerate(pool.map(one, range(0, len(left), per)), 1):
            if i % 500 == 0:
                print('%d of %d, %ds' % (min(i * per, len(left)), len(left), time.time() - t0), flush=True)
    print('%d of %d lines read, %ds' % (len([t for t in todo if t in got]), len(todo), time.time() - t0), flush=True)
    return got


def written():
    """The files of lines (and not of readings of them)."""
    return sorted(os.path.basename(p) for p in glob.glob(os.path.join(NET, '*.tsv'))
                  if not os.path.basename(p).startswith('blind-'))


def lines_of(name):
    return list(dict.fromkeys(row.split('\t')[0] for row in open(os.path.join(NET, name), encoding='utf-8') if '\t' in row))


def blind(names):
    """Every line of the files named, read blind -> data/net/blind-<file>  (sentence <tab> nine scores, 0-9, in the order
    of FEELINGS).  The readings are kept in build/blind/ as they come, and carried on from there."""
    keep = os.path.join(ROOT, 'build', 'blind')
    os.makedirs(keep, exist_ok=True)
    got = read_all(list(dict.fromkeys(t for name in names for t in lines_of(name))), os.path.join(keep, 'pass1.tsv'), 10, ANSWER_MODEL)
    for name in names:
        mine = lines_of(name)
        with open(os.path.join(NET, 'blind-' + name), 'w', encoding='utf-8') as fh:
            fh.writelines('%s\t%s\n' % (t, ' '.join(map(str, got[t]))) for t in mine if t in got)
        print('data/net/blind-%s: %d of %d' % (name, len([t for t in mine if t in got]), len(mine)))


THIRD_MODEL = 'anthropic/claude-sonnet-5.5'


def settle(names, count=False):
    """Where the writer of a line and its reader take it for opposite things (disputed() in tools/train.py), or the reader
    hears sarcasm in a line nobody was asked to make sarcastic (and is not sure of it, or the writer scored it as no
    complaint), a better reader reads it, as blind as the first, and its scores take the first one's place (marked with
    an s in a third column).  On the hand-written lines it hears 98
    sarcastic ones in a hundred and leaves 97 sincere ones alone; it costs twenty times as much, so it reads only these."""
    import train
    asked = {}

    def odd(writer, reader):
        return writer[6] < 0 and reader[6] >= 0.4 and (reader[6] < 0.95 or train.mood_of(writer, train.HEARD) != 2)
    for name in names:
        marked = {row.split('\t')[0] for row in open(os.path.join(NET, 'blind-' + name), encoding='utf-8') if row.count('\t') > 1}
        for text, writer, reader in train.read(name):
            if reader and text not in marked and (train.disputed(writer, reader) or odd(writer, reader)):
                asked.setdefault(name, []).append(text)
    todo = list(dict.fromkeys(t for texts in asked.values() for t in texts))
    print('%d lines to settle: %s' % (len(todo), ', '.join('%s %d' % (n, len(v)) for n, v in asked.items())), flush=True)
    if count:
        return
    got = read_all(todo, os.path.join(ROOT, 'build', 'blind', 'third.tsv'), 40, THIRD_MODEL, 16)
    for name, texts in asked.items():
        path, theirs = os.path.join(NET, 'blind-' + name), set(texts)
        rows = [row.rstrip('\n') for row in open(path, encoding='utf-8')]
        with open(path, 'w', encoding='utf-8') as fh:
            for row in rows:
                text = row.split('\t')[0]
                fh.write('%s\t%s\ts\n' % (text, ' '.join(map(str, got[text]))) if text in theirs and text in got else row + '\n')


if __name__ == '__main__':
    if not KEY:
        raise SystemExit('no gateway key: put AI_GATEWAY_API_KEY=... in .env.local')
    os.makedirs(NET, exist_ok=True)
    step = sys.argv[1] if len(sys.argv) > 1 else ''
    if step == 'write':
        write(int(sys.argv[2]) if len(sys.argv) > 2 else 1150)
    elif step == 'sarcasm':
        added = gather(os.path.join(NET, 'sarcasm.tsv'), [SARCASM.format(n=PER_CALL)] * 5, workers=5)
        print('added %d sentences' % added)
    elif step == 'lessons':
        lessons(int(sys.argv[2]) if len(sys.argv) > 2 else 120)
    elif step == 'lessons2':
        lessons(int(sys.argv[2]) if len(sys.argv) > 2 else 200, second=True)
    elif step == 'lessons3':                 # plain twins for sarcasm that has no pleasant word; kept with round two
        lessons(int(sys.argv[2]) if len(sys.argv) > 2 else 40, second=True, plain=True)
    elif step == 'lessons4':                 # the third round: every mood, warm messages, new sarcasm
        lessons(int(sys.argv[2]) if len(sys.argv) > 2 else 240, third=True)
    elif step == 'kindly':                   # warm messages with no twin; kept with the third round
        lessons(int(sys.argv[2]) if len(sys.argv) > 2 else 72, kindly=True)
    elif step == 'swearing':                 # swearing and insults in every mood (see SWEAR)
        lessons(int(sys.argv[2]) if len(sys.argv) > 2 else 72, swear=True, hostile='hostile' in sys.argv[3:])
    elif step == 'slang':                    # chat slang and interjections in every mood (see SLANG)
        lessons(int(sys.argv[2]) if len(sys.argv) > 2 else 48, slang=True)
    elif step == 'lessons6':                 # worried questions, feelings turned by but, emoticons (see WORRYQ)
        lessons(int(sys.argv[2]) if len(sys.argv) > 2 else 48, gaps=True)
    elif step == 'lessons7':                 # the ninth round: worry (questions, plain lines) and contrast, with twins
        lessons(int(sys.argv[2]) if len(sys.argv) > 2 else 114, ninth=True)
    elif step == 'lessons8':                 # the tenth round: a feeling named and not felt, plain questions, warmth after a question
        lessons(int(sys.argv[2]) if len(sys.argv) > 2 else 96, tenth=True, only=sys.argv[3] if len(sys.argv) > 3 else 'nqt')
    elif step == 'lessons9':                 # the eleventh round: praise that is meant, and a question that names a feeling
        lessons(int(sys.argv[2]) if len(sys.argv) > 2 else 32, eleventh=True, only=sys.argv[3] if len(sys.argv) > 3 else 'ppxa')
    elif step == 'lessons5':                 # the fourth round of sarcasm, in the registers of rounds 4 to 6
        lessons(int(sys.argv[2]) if len(sys.argv) > 2 else 48, fourth=True)
    elif step == 'caps':                     # lines typed in capitals, in every mood (see CAPS)
        lessons(int(sys.argv[2]) if len(sys.argv) > 2 else 24, caps=True)
    elif step == 'blind':                    # the second teacher: every line read again by somebody who sees only the line
        blind(sys.argv[2:] or written())
    elif step == 'settle':                   # a better reader, for the lines the writer and the first reader dispute
        settle([a for a in sys.argv[2:] if a != 'count']          # (the files lines are only measured with stay as they are)
               or [n for n in written() if not n.startswith('probe') and n != 'sarcasm.tsv'], 'count' in sys.argv)
    elif step == 'score':
        score(sys.argv[2])
    else:
        raise SystemExit(__doc__)
    print('tokens: larger model %d in, %d out; the better reader %d in, %d out' % tuple(spent.values()))

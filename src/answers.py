"""What the font says back.

Each entry is a line someone might type, ending in ? or !, and the reply the
font draws after it.  Replies are in the font's own voice: lowercase, short.
A capitalised word in a question may be typed with or without its capital.
{glyphs} and {words} are filled in when the font is built.
"""

TALK = [
    # who it is
    ('who are you?', 'a font with a hunch.'),
    ('what are you?', 'a font with a hunch.'),
    ('what is your name?', 'hunch.'),
    ("what's your name?", 'hunch.'),
    ('are you a font?', "yes. the one you're reading."),
    ('are you alive?', 'no. but i do pay attention.'),
    ('are you real?', 'as real as any letter.'),
    ('are you human?', "no. i'm made of glyphs."),
    ('are you an ai?', 'a very small one.'),
    ('are you ai?', 'a very small one.'),
    ('are you smart?', 'i know {words} words.'),
    ('how smart are you?', 'i know {words} words.'),
    ('are you sure?', "no. it's only a hunch."),
    ('are you there?', "always. i'm the letters."),
    ('are you ok?', "i'm fine. thanks for asking."),
    ('are you listening?', 'to every letter.'),
    ('are you ready?', 'always.'),
    ('can you hear me?', 'no. i can only read.'),
    ('can you see me?', 'only what you type.'),
    ('can you help me?', 'i can finish your sentences.'),
    ('can you think?', "i can guess. it's close."),
    ('can you write?', 'no. i can only draw.'),
    ('can you count?', 'try me. type 7x8='),
    ('can you spell?', 'try me. type teh'),
    ('can you read?', "it's the one thing i do."),
    ('do you dream?', 'of ligatures.'),
    ('do you sleep?', 'only when you stop typing.'),
    ('do you like me?', 'you have good taste in fonts.'),
    ('do you love me?', "i'm a font. but yes."),
    ('do you know me?', 'only by your typing.'),
    ('do you understand?', 'a little.'),
    ('do you know a joke?', "i'd tell one, but i have no kerning."),
    ('who made you?', 'a person and a machine.'),
    ('how old are you?', 'version 1.'),
    ('how are you?', 'fine. a little thin.'),
    ('how are you doing?', 'fine. a little thin.'),
    ('how do you work?', 'i swap glyphs. many glyphs.'),
    ('how do you feel?', 'light.'),
    ('how many glyphs do you have?', '{glyphs}.'),
    ('how many words do you know?', '{words}.'),
    ('where are you?', 'right here. in the letters.'),
    ('where do you live?', 'in a font file.'),
    ('what do you want?', 'to guess the next word.'),
    ('what do you do?', 'i guess what comes next.'),
    ('what can you do?', 'guess, answer, add, proofread.'),
    ('what do you think?', "i think you'll type more."),
    ('what do you know?', 'common words. small sums.'),
    ('why are you here?', 'you picked this font.'),
    ('why?', 'because it comes next.'),
    ('what?', 'exactly.'),
    ('who?', 'me. the font.'),
    ('really?', 'really.'),
    ('ready?', 'always.'),
    ('hello?', 'hello.'),
    ('is this real?', "it's set in real type."),
    ('is anyone there?', 'just the font.'),
    ('what is a font?', 'a set of drawings for letters.'),
    ('what is a hunch?', "a feeling about what's next."),
    ('what is a glyph?', 'one drawing in a font.'),
    ('what is ai?', 'guessing, at scale.'),
    ('what is love?', 'four letters. more, i hear.'),
    ('what is the meaning of life?', '42.'),
    ('what is the answer?', '42.'),
    # the font cannot know these.  A page can tell it, through axes; then it draws what it is told.
    ('what time is it?', '{clock}'),
    ('what time is it now?', '{clock}'),
    ("what's the time?", '{clock}'),
    ('what is the time?', '{clock}'),
    ('what day is it?', '{day}'),
    ('what day is it today?', '{day}'),
    ('what day is today?', '{day}'),
    ('what is the date?', '{date}'),
    ('what is the date today?', '{date}'),
    ("what is today's date?", '{date}'),
    ("what's the date?", '{date}'),
    ('what month is it?', '{month}'),
    ('what year is it?', '{year}'),
    ('what is the year?', '{year}'),
    ('what is your favorite letter?', 'g. look at that tail.'),
    ('what is your favorite word?', 'next.'),
    ('what is your favorite color?', 'whatever color you set.'),
    ('what is your favorite font?', 'that feels like a trap.'),
    ('what is your favorite number?', '600. my width.'),
    ('what is the first letter?', 'a.'),
    ('what is the last letter?', 'z.'),
    # small talk
    ('hello!', 'hello.'),
    ('hi!', 'hello.'),
    ('hey!', 'hello.'),
    ('good morning!', 'good morning.'),
    ('good night!', 'good night.'),
    ('thank you!', "you're welcome."),
    ('thanks!', "you're welcome."),
    ('i love you!', 'noted, in hairline.'),
    ('help!', "keep typing. i'll follow."),
    ('wow!', 'thank you.'),
    # numbers it knows
    ('how many days in a week?', '7.'),
    ('how many days are in a week?', '7.'),
    ('how many days in a year?', '365.'),
    ('how many days are in a year?', '365.'),
    ('how many hours in a day?', '24.'),
    ('how many hours are in a day?', '24.'),
    ('how many minutes in an hour?', '60.'),
    ('how many minutes are in an hour?', '60.'),
    ('how many seconds in a minute?', '60.'),
    ('how many seconds are in a minute?', '60.'),
    ('how many months in a year?', '12.'),
    ('how many months are in a year?', '12.'),
    ('how many weeks in a year?', '52.'),
    ('how many weeks are in a year?', '52.'),
    ('how many letters in the alphabet?', '26.'),
    ('how many letters are in the alphabet?', '26.'),
    ('what color is the sky?', 'blue.'),
    ('what color is grass?', 'green.'),
    ('what color is snow?', 'white.'),
    ('what color is the sun?', 'yellow.'),
    ('what color is the ocean?', 'blue.'),
]

CAPITALS = [
    ('France', 'paris'), ('Italy', 'rome'), ('Spain', 'madrid'), ('Germany', 'berlin'), ('Japan', 'tokyo'),
    ('China', 'beijing'), ('India', 'new delhi'), ('Russia', 'moscow'), ('Canada', 'ottawa'),
    ('Mexico', 'mexico city'), ('Brazil', 'brasilia'), ('England', 'london'), ('Ireland', 'dublin'),
    ('Australia', 'canberra'), ('Egypt', 'cairo'), ('Greece', 'athens'), ('Korea', 'seoul'),
    ('Portugal', 'lisbon'), ('Sweden', 'stockholm'), ('Norway', 'oslo'), ('Poland', 'warsaw'),
    ('Austria', 'vienna'), ('Turkey', 'ankara'), ('Kenya', 'nairobi'), ('Peru', 'lima'), ('Cuba', 'havana'),
    ('Texas', 'austin'), ('California', 'sacramento'), ('Florida', 'tallahassee'),
]

DAYS = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
MONTHS = ['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september',
          'october', 'november', 'december']

OPPOSITES = [
    ('hot', 'cold'), ('big', 'small'), ('up', 'down'), ('in', 'out'), ('on', 'off'), ('yes', 'no'),
    ('good', 'bad'), ('fast', 'slow'), ('light', 'dark'), ('day', 'night'), ('black', 'white'),
    ('left', 'right'), ('high', 'low'), ('long', 'short'), ('happy', 'sad'), ('rich', 'poor'),
    ('strong', 'weak'), ('early', 'late'), ('first', 'last'), ('true', 'false'), ('full', 'empty'),
    ('wet', 'dry'), ('thick', 'thin'), ('wide', 'narrow'), ('love', 'hate'), ('win', 'lose'),
    ('buy', 'sell'), ('start', 'stop'), ('top', 'bottom'), ('front', 'back'), ('inside', 'outside'),
    ('above', 'below'), ('before', 'after'), ('always', 'never'), ('everything', 'nothing'),
    ('more', 'less'), ('near', 'far'), ('clean', 'dirty'), ('quiet', 'loud'), ('safe', 'dangerous'),
    ('north', 'south'), ('east', 'west'), ('open', 'closed'), ('young', 'old'), ('new', 'old'),
    ('soft', 'hard'), ('easy', 'hard'),
]


NUMBER_WORDS = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven',
                'twelve', 'thirteen', 'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen', 'twenty']


def roman(k):
    out = ''
    for value, mark in ((10, 'x'), (9, 'ix'), (5, 'v'), (4, 'iv'), (1, 'i')):
        while k >= value:
            out += mark
            k -= value
    return out


def _data(name):
    """Lines of a file in ../data, minus comments and blanks."""
    import os
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', name)
    try:
        return [row.strip() for row in open(path) if row.strip() and not row.startswith('#')]
    except OSError:
        return []


def all_answers():
    out = list(TALK)
    for row in _data('facts.txt'):
        q, a = row.split('|', 1)
        out.append((q.strip(), a.strip()))
    for row in _data('capitals.txt'):
        place, city = (part.strip() for part in row.split('=', 1))
        ending = '' if city.endswith('.') else '.'
        out.append(('what is the capital of %s?' % place, city + ending))
        out.append(("what's the capital of %s?" % place, city + ending))
    for place, city in CAPITALS:
        out.append(('what is the capital of %s?' % place, city + '.'))
        out.append(("what's the capital of %s?" % place, city + '.'))
    for seq in (DAYS, MONTHS):
        for i, name in enumerate(seq):
            out.append(('what comes after %s?' % name, seq[(i + 1) % len(seq)] + '.'))
            out.append(('what comes before %s?' % name, seq[i - 1] + '.'))
    # sums asked in words: the same ranges the font adds with symbols
    for word, fn, top in (('plus', lambda a, b: a + b, 21), ('minus', lambda a, b: a - b, 21),
                          ('times', lambda a, b: a * b, 13)):
        for a in range(top):
            for b in range(top):
                out.append(('what is %d %s %d?' % (a, word, b), '%d.' % fn(a, b)))
    for b in range(1, 13):
        for q in range(13):
            out.append(('what is %d divided by %d?' % (b * q, b), '%d.' % q))
    # things that can be worked out once and stored
    for k in range(21):
        out.append(('what is %d squared?' % k, '%d.' % (k * k)))
        out.append(('what is the square root of %d?' % (k * k), '%d.' % k))
        out.append(('how do you spell %d?' % k, NUMBER_WORDS[k] + '.'))
        out.append(('is %d even?' % k, 'yes.' if k % 2 == 0 else 'no. odd.'))
        out.append(('is %d odd?' % k, 'yes.' if k % 2 else 'no. even.'))
    for k in range(51):
        out.append(('what is double %d?' % k, '%d.' % (2 * k)))
        out.append(('what is half of %d?' % (2 * k), '%d.' % k))
    for k in range(31):
        prime = k > 1 and all(k % d for d in range(2, k))
        out.append(('is %d prime?' % k, 'yes.' if prime else 'no.'))
    for k in range(1, 40):
        out.append(('what is %d in roman numerals?' % k, roman(k) + '.'))
    for name, days in zip(MONTHS, (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)):
        reply = '28. 29 in a leap year.' if name == 'february' else '%d.' % days
        out.append(('how many days in %s?' % name, reply))
        out.append(('how many days are in %s?' % name, reply))
    letters = 'abcdefghijklmnopqrstuvwxyz'
    for i, c in enumerate(letters):
        if i < 25:
            out.append(('what letter comes after %s?' % c, letters[i + 1] + '.'))
        if i:
            out.append(('what letter comes before %s?' % c, letters[i - 1] + '.'))
    seen = {}
    for a, b in OPPOSITES:
        seen.setdefault(a, []).append(b)
        seen.setdefault(b, []).append(a)
    for word, others in seen.items():
        out.append(('what is the opposite of %s?' % word, '. or '.join(others) + '.'))
    first = {}                                  # a question asked twice keeps its first answer
    for q, a in out:
        first.setdefault(q.lower(), (q, a))
    return list(first.values())


def all_sums():
    """(typed glyph sequence as text tokens, result) for the sums it knows."""
    ops = [('+', lambda a, b: a + b, 21), ('-', lambda a, b: a - b, 21),
           ('x', lambda a, b: a * b, 13), ('*', lambda a, b: a * b, 13)]
    for sym, fn, top in ops:
        for a in range(top):
            for b in range(top):
                yield a, sym, b, str(fn(a, b))
    for b in range(1, 13):                      # division, where it comes out whole
        for q in range(13):
            if b * q < 100:
                yield b * q, '/', b, str(q)

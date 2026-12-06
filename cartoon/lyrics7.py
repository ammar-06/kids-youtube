"""Songs for videos 55-66 (all fast). Writes videos/2026-12-07 - <Title>/{lyrics,style,seconds}.txt

    python cartoon/lyrics7.py          (never overwrites a folder that already has a song)
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATE = "2026-12-07"
F = "clear warm friendly female lead vocal"
M = "warm friendly male lead vocal with a big smile"
STYLE = ("children's song, {sound}, major key, {bpm} bpm, fast tempo, loud powerful mix, {voice}, energetic and excited, "
         "clear pronunciation of every word, kids choir shouts along on the chorus, happy, fun, professional studio production")


def song(intro, v1, chorus, v2, v3, v4, v5, outro):
    parts = [("Intro", intro), ("Verse 1", v1), ("Chorus", chorus), ("Verse 2", v2), ("Verse 3", v3), ("Chorus", chorus),
             ("Verse 4", v4), ("Verse 5", v5), ("Chorus", chorus), ("Outro", outro)]
    return "\n\n".join(f"[{h}]\n" + "\n".join(ls) for h, ls in parts) + "\n"


SONGS = {
    "Wash Your Hands": (("bouncy bubblegum pop, ukulele, hand claps, bubbly synths, punchy drums, loud hand claps", 132, F), song(
        ["Turn on the tap, it's time to wash!", "Splish, splash, splosh, splish, splash, splosh!"],
        ["Wet your hands under the water,", "Mo and Zara, son and daughter!", "Squirt the soap, one, two, three,", "Bubbles, bubbles, look at me!"],
        ["Wash, wash, wash your hands,", "Scrub, scrub, scrub, the bubble band!", "Wash, wash, wash them clean,", "The cleanest hands you've ever seen!"],
        ["Rub your palms round and round,", "Make a squishy, squeaky sound!", "Backs of hands and in between,", "Wiggle fingers, nice and clean!"],
        ["Scrub your thumbs and fingertips,", "Under nails and round the tips!", "Count to twenty, nice and slow,", "Scrub, scrub, scrub, and there we go!"],
        ["Rinse the bubbles down the drain,", "Splash, splash, splash, like summer rain!", "Dry your hands, pat, pat, pat,", "Fluffy towel, how about that!"],
        ["Biscuit's paws are muddy too,", "Woof, woof, woof, a bath for you!", "Grandpa washes before he eats,", "Clean hands for yummy treats!"],
        ["Wet and soap and scrub and dry,", "Germs are gone, so wave bye-bye!", "Clean hands, high five, the job is done,", "Bye-bye, friends, that was fun!"])),

    "Get Dressed": (("fast funky pop, slap bass, horns, bouncy drums, finger snaps, loud hand claps", 130, M), song(
        ["Wake up, wake up, it's a brand new day!", "Let's get dressed and go out to play!"],
        ["Put on your shirt, pull it down,", "Pop your head out, look around!", "One arm in and two arms in,", "Shirt is on, now let's begin!"],
        ["Get dressed, get dressed, one, two, three,", "Get dressed quick, as quick can be!", "Get dressed, get dressed, look at you,", "Ready, steady, hip hip hooray, woo!"],
        ["Pull your pants up, one leg, two,", "Hop, hop, hop, that's what we do!", "Zip the zipper, zip, zip, zip,", "Snap the button, don't you slip!"],
        ["Socks on feet, left and right,", "Wiggle your toes, they fit just right!", "Shoes on next, stomp, stomp, stomp,", "Tie the laces, jump and romp!"],
        ["Dad puts on his big blue hat,", "Mom twirls in her dress like that!", "Grandpa buttons up his coat,", "Then he sings a happy note!"],
        ["Biscuit wears a little bow,", "Woof, woof, woof, he steals the show!", "Zara brushes all her hair,", "Brush, brush, brush, there, there, there!"],
        ["Shirt and pants and socks and shoes,", "Hat and coat, so many to choose!", "All dressed up, the job is done,", "Bye-bye, friends, let's go have fun!"])),

    "First Day of School": (("upbeat pop rock, bright electric guitars, punchy drums, glockenspiel, loud hand claps", 134, F), song(
        ["Grab your backpack, out the door!", "First day of school, let's go explore!"],
        ["Hop on the school bus, beep, beep, beep,", "Find a seat and wave, don't sleep!", "Round the corner, here we are,", "School's not very far, far, far!"],
        ["School, school, school is cool,", "Learning, playing at our school!", "School, school, raise your hand,", "Clap your hands, the best in the land!"],
        ["Hello, teacher, hello, friends,", "Shake a hand, the fun begins!", "Hang your coat up on the hook,", "Find your desk and grab a book!"],
        ["Count to ten, one, two, three,", "Four, five, six, it's fun, you see!", "Sing the ABC out loud,", "Clap and cheer and make us proud!"],
        ["Paint a picture, red and blue,", "Glue and glitter, sticky too!", "Out to play at recess time,", "Swing and slide and climb, climb, climb!"],
        ["Biscuit waits outside the gate,", "Woof, woof, woof, he just can't wait!", "Mom and Dad give a big hug,", "Snuggle tight, as snug as a bug!"],
        ["Bus and teacher, friends and books,", "Paint and play in all the nooks!", "Home time now, the school day's done,", "Bye-bye, friends, school is fun!"])),

    "Hide and Seek": (("fast playful pop, pizzicato strings, marimba, bouncy drums, whistles, loud hand claps", 132, F), song(
        ["Let's play a game, it's hide and seek!", "Cover your eyes and do not peek!"],
        ["Count to ten, one, two, three,", "Four, five, six, where can they be?", "Seven, eight, nine and ten,", "Ready or not, here I come, friends!"],
        ["Hide and seek, hide and seek,", "Where are you hiding? Take a peek!", "Hide and seek, look high and low,", "Found you, found you, there you go!"],
        ["Is Mo behind the big green tree?", "Tiptoe, tiptoe, quiet as can be!", "Peekaboo, I see your toes,", "Found you, Mo, and off he goes!"],
        ["Is Zara under the slide?", "Look and look on every side!", "Giggle, giggle, I hear a sound,", "Found you, Zara, spin around!"],
        ["Grandpa hides behind the chair,", "Silly Grandpa, I see your hair!", "Mom and Dad behind the door,", "Found you both, let's play some more!"],
        ["Where is Biscuit? Woof, woof, woof!", "Hiding up on the doghouse roof!", "Wag your tail, you can't hide,", "Found you, Biscuit, jump with pride!"],
        ["Tree and slide and chair and door,", "Hide and seek, let's play once more!", "Everyone's found, the game is done,", "Bye-bye, friends, that was fun!"])),

    "Tea Party": (("bouncy jazzy swing pop, piano, clarinet, brushed drums, walking bass, loud hand claps", 128, F), song(
        ["Teddy, dolly, take a seat!", "It's a tea party, what a treat!"],
        ["Set the table, plates and cups,", "Napkins folded, all lined up!", "Spoons and forks for everyone,", "Tea party time has just begun!"],
        ["Tea party, tea party, sip, sip, sip,", "Pinkies up and take a sip!", "Tea party, tea party, clink, clink, clink,", "Cheers, my friends, let's have a drink!"],
        ["Pour the tea from the pot so high,", "Careful, careful, don't let it fly!", "Milk and sugar, stir, stir, stir,", "Teddy says, oh, yes, kind sir!"],
        ["Here's a cake with cherries on top,", "Cut a slice and do not drop!", "Cookies, cookies, crunch, crunch, crunch,", "Yummy, yummy, munch, munch, munch!"],
        ["Grandpa bows, how do you do?", "Mom does a curtsy, so polite too!", "Dad tells a joke, ha, ha, hee,", "Everybody laughs with glee!"],
        ["Biscuit begs for a cookie bite,", "Woof, woof, woof, oh, what a sight!", "Mo says please and thank you too,", "Sharing cake with me and you!"],
        ["Cups and tea and cake so sweet,", "Cookies, cherries, what a treat!", "Wash the cups, the party's done,", "Bye-bye, friends, that was fun!"])),

    "Boats on the Water": (("fast sea pop, accordion, ukulele, stomping drums, whistles, loud hand claps", 136, M), song(
        ["Ahoy, ahoy, let's go to sea!", "Boats on the water, you and me!"],
        ["Row, row, row the little boat,", "Pull the oars and keep afloat!", "Forward, back, forward, back,", "Row the boat along the track!"],
        ["Boats on the water, bobbing along,", "Rock and sway and sing our song!", "Boats on the water, splash, splash, splash,", "Riding waves with a great big dash!"],
        ["Raise the sail up to the sky,", "Feel the wind go whooshing by!", "Lean to the left, lean to the right,", "Hold the rope and hold it tight!"],
        ["Speedboat zooms, vroom, vroom, vroom,", "Bouncing over waves, zoom, zoom!", "Splash, the water in my face,", "Speedboat, speedboat, win the race!"],
        ["Grandpa fishes from the dock,", "Waiting, waiting, tick, tock, tock!", "Dad reels in a great big fish,", "Mom says, make a happy wish!"],
        ["Biscuit wears a life jacket,", "Woof, woof, woof, he's making a racket!", "Wave to the ducks, quack, quack, quack,", "Seagulls squawk, then fly right back!"],
        ["Row and sail and zoom so fast,", "Fishing boats go floating past!", "Back to the dock, the trip is done,", "Bye-bye, friends, that was fun!"])),

    "Desert Adventure": (("fast desert groove pop, hand drums, darbuka, plucky oud, bright synths, loud hand claps", 128, M), song(
        ["Hot, hot, hot, the sun is high!", "Desert adventure, wave hi, hi!"],
        ["Ride the camel, bumpy, bumpy,", "Up and down, so lumpy, lumpy!", "Hold on tight and sway along,", "Camel ride and camel song!"],
        ["Desert adventure, sand so hot,", "Hop, hop, hop, from spot to spot!", "Desert adventure, sun so bright,", "Shade your eyes from all the light!"],
        ["Hot sand, hot sand, ouch, ouch, ouch,", "Hop, hop, hop, don't be a grouch!", "Put on your hat and shade your face,", "Desert fun all over the place!"],
        ["Dig in the sand and find a shell,", "Build a sandcastle, build it well!", "Shake your hips in the desert breeze,", "Wiggle, wiggle, if you please!"],
        ["Dad finds water at the oasis,", "Splash it on our happy faces!", "Grandpa naps beneath a tree,", "Snore, snore, snore, oh, let him be!"],
        ["Biscuit chases a lizard round,", "Woof, woof, woof, along the ground!", "Mo and Zara count the stars,", "Twinkle, twinkle, near and far!"],
        ["Camel, sand and sunshine bright,", "Twinkling stars across the night!", "Wave goodbye, the trip is done,", "Bye-bye, friends, that was fun!"])),

    "Up in the Clouds": (("dreamy fast dance pop, sparkly synths, harp glissandos, bouncy drums, loud hand claps", 130, F), song(
        ["Hold my hand and fly so high!", "Up in the clouds, up in the sky!"],
        ["Flap your arms and up you go,", "Look at the houses way below!", "Fly to the left, fly to the right,", "Flying high with all your might!"],
        ["Up in the clouds, fluffy and white,", "Bounce, bounce, bounce with all your might!", "Up in the clouds, soft as can be,", "Jump on a cloud with me, with me!"],
        ["Bounce on a cloud, boing, boing, boing,", "Up and down, we're bouncing, boing!", "Roll on a cloud, a fluffy bed,", "Roly-poly, over your head!"],
        ["Slide down a rainbow, wheee, wheee, wheee,", "Red and yellow, green, so free!", "Catch a star, it twinkles bright,", "Hold it close and hold it tight!"],
        ["Mom and Dad float like balloons,", "Grandpa sings some happy tunes!", "Wave to a bird, tweet, tweet, tweet,", "Flying birds are oh so sweet!"],
        ["Biscuit flies with his floppy ears,", "Woof, woof, woof, the sky is clear!", "Zara counts the clouds go by,", "One, two, three across the sky!"],
        ["Flap and bounce and slide so high,", "Up in the clouds, up in the sky!", "Floating down, our flight is done,", "Bye-bye, friends, that was fun!"])),

    "Ice Cream Truck": (("bouncy happy pop, music box melody, toy piano, glockenspiel, punchy drums, loud hand claps", 136, F), song(
        ["Ding-a-ling, ding-a-ling, what's that sound?", "The ice cream truck is coming round!"],
        ["Run, run, run, down the street,", "Ice cream, ice cream, what a treat!", "Wave your hands and shout, stop, stop!", "Get in line and hop, hop, hop!"],
        ["Ice cream, ice cream, yummy in my tummy,", "Cold and sweet and oh so yummy!", "Ice cream, ice cream, lick, lick, lick,", "Eat it up before it drips!"],
        ["Strawberry pink and chocolate brown,", "The best ice cream in all the town!", "Vanilla white and mint so green,", "The biggest cone you've ever seen!"],
        ["Sprinkles, sprinkles, shake, shake, shake,", "Rainbow sprinkles, for goodness sake!", "Cherry on top, plop, plop, plop,", "Tall, tall, tall, don't let it drop!"],
        ["Oh no, it's melting, drip, drip, drop,", "Lick it fast, don't let it stop!", "Brain freeze, brrr, Dad holds his head,", "Grandpa laughs until he's red!"],
        ["Biscuit gets a doggy cup,", "Woof, woof, woof, he licks it up!", "Mom says thank you with a smile,", "Wave to the truck, see you in a while!"],
        ["Pink and brown and white and green,", "Sprinkles, cherries in between!", "Wipe your face, the ice cream's done,", "Bye-bye, friends, that was fun!"])),

    "Hello Echo": (("big mountain pop anthem, acoustic guitars, stomping drums, yodel shouts, brass, loud hand claps", 134, M), song(
        ["Up the mountain, way up high!", "Let's shout hello into the sky!"],
        ["Cup your hands and shout hello,", "Hello, hello, the echo goes!", "Shout it loud and shout it clear,", "Listen, listen, can you hear?"],
        ["Hello, echo, echo, echo,", "Shout it high and shout it low!", "Hello, echo, can you hear?", "Echo, echo, loud and clear!"],
        ["Climb the rocks, step by step,", "Up we go with lots of pep!", "Wave to the eagle flying by,", "Spread your wings and touch the sky!"],
        ["Splash in the waterfall, splash, splash, splash,", "Cold, cold water, what a crash!", "Shake the water off your head,", "Shiver, shiver, nose so red!"],
        ["Grandpa yodels, yodel-ay-hee,", "Mom and Dad yodel with glee!", "Yodel high and yodel low,", "Yodel-ay-hee, here we go!"],
        ["Biscuit barks, woof, woof, woof,", "Echo, echo, woof, woof, woof!", "Mo and Zara whisper shh,", "Quiet echo, hush, hush, hush!"],
        ["Climb and splash and yodel too,", "The echo says, I love you too!", "Down the mountain, the day is done,", "Bye-bye, friends, that was fun!"])),

    "Candy Land Dance": (("sugary fast electro pop, bouncy synth bass, sparkly bells, chiptune bleeps, punchy drums, loud hand claps", 130, F), song(
        ["Welcome, welcome, to Candy Land!", "Come and dance to the candy band!"],
        ["Lollipop trees, swirly and tall,", "Lick, lick, lick, the best of all!", "Spin like a lollipop, round and round,", "Swirly, swirly, to the ground!"],
        ["Candy Land, Candy Land, dance, dance, dance,", "Jump like a jelly bean, take a chance!", "Candy Land, Candy Land, sweet, sweet, sweet,", "Wiggle and jiggle and stomp your feet!"],
        ["Jelly beans bounce, boing, boing, boing,", "Red and green, we're bouncing, boing!", "Gumdrops jump, hop, hop, hop,", "Bounce to the gumdrop mountain top!"],
        ["Chocolate river, brown and sweet,", "Row the boat, don't wet your feet!", "Candy canes, stripy red,", "Bend like a candy cane, bend your head!"],
        ["Grandpa wobbles like jelly, wiggle, wiggle,", "Mom and Dad begin to giggle!", "Marshmallow clouds, so soft and white,", "Squish, squish, squish, they feel just right!"],
        ["Biscuit sniffs a cookie house,", "Woof, woof, woof, a gingerbread mouse!", "Mo and Zara brush their teeth,", "Brush, brush, brush, up top and beneath!"],
        ["Lollipops and jelly beans,", "The sweetest land you've ever seen!", "Brush your teeth, the dance is done,", "Bye-bye, friends, that was fun!"])),

    "Be Kind": (("warm uplifting fast pop, acoustic guitar, piano, bright bells, punchy drums, loud hand claps", 128, M), song(
        ["Be kind, be kind, everyone!", "Kindness makes the day more fun!"],
        ["Share your toys with all your friends,", "Take a turn, the fun never ends!", "One for you and one for me,", "Sharing makes us happy, see?"],
        ["Be kind, be kind, every day,", "Help a friend along the way!", "Be kind, be kind, give a smile,", "Kindness lasts a long, long while!"],
        ["Say hello and wave hi, hi,", "Wave to friends who pass you by!", "Give a hug when friends are sad,", "Hugs make sad friends feel glad!"],
        ["Help a friend who falls right down,", "Pick them up and turn that frown!", "Lend a hand and hold it tight,", "Helping friends feels just right!"],
        ["Say please and say thank you too,", "Mom and Dad are proud of you!", "Grandpa holds the door, hooray,", "After you, my friend, okay!"],
        ["Biscuit shares his favorite ball,", "Woof, woof, woof, it's fun for all!", "Mo and Zara help to clean,", "The kindest kids you've ever seen!"],
        ["Share and help and hug and smile,", "Be kind, be kind, all the while!", "Kind hearts shine, the song is done,", "Bye-bye, friends, be kind to everyone!"])),
}

ORDER = list(SONGS)


def folder(title):
    return os.path.join(ROOT, "videos", f"{DATE} - {title}")


if __name__ == "__main__":
    import sys
    sys.path.insert(0, ROOT)
    import make_video as mv
    for title, ((sound, bpm, voice), text) in SONGS.items():
        d = folder(title)
        n = len(mv.lyric_lines(text))
        assert n == 38, (title, n)
        if os.path.exists(os.path.join(d, "words.json")):
            continue
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "lyrics.txt"), "w", encoding="utf-8").write(text)
        open(os.path.join(d, "style.txt"), "w", encoding="utf-8").write(STYLE.format(sound=sound, bpm=bpm, voice=voice))
        open(os.path.join(d, "seconds.txt"), "w").write("135")
        print("ok", d)

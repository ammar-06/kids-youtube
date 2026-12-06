"""Songs for videos 43-54 (all fast). Writes videos/2026-12-07 - <Title>/{lyrics,style,seconds}.txt

    python cartoon/lyrics6.py          (never overwrites a folder that already has a song)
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
    "Zoo Day": (("fast jungle pop, bouncy marimba, tribal drums, ukulele, loud hand claps, animal sounds", 134, F), song(
        ["Hop on the bus, it's zoo day!", "Let's see the animals, hip hooray!"],
        ["Elephant swings his trunk so long,", "Stomp, stomp, stomp, he's big and strong!", "Swing your arm from side to side,", "Elephant walk with giant strides!"],
        ["Zoo day, zoo day, what a zoo,", "Animals dancing just like you!", "Zoo day, zoo day, jump and shout,", "Wiggle your body all about!"],
        ["Giraffe is tall, stretch up high,", "Reach your neck up to the sky!", "Munch, munch, leaves from the tree,", "Tall giraffe, so tall is he!"],
        ["Monkeys swing from tree to tree,", "Ooh, ooh, ah, ah, look at me!", "Scratch your head and jump around,", "Silly monkeys, up and down!"],
        ["Lion shakes his mane, roar, roar!", "Hear him roar, a mighty roar!", "Penguins waddle, left and right,", "Flap your flippers, hold on tight!"],
        ["Biscuit sees a kangaroo,", "Hop, hop, hop, he's hopping too!", "Zara waves to the big brown bear,", "Wave hello, he's over there!"],
        ["Swing and stomp and stretch and hop,", "Animal dancing, never stop!", "Wave goodbye, the zoo is done,", "Bye-bye, friends, the zoo was fun!"])),

    "Firefighter Heroes": (("driving rock pop, big drums, electric guitars, brass stabs, siren synth, loud hand claps", 138, M), song(
        ["Ring, ring, ring, the bell is ringing!", "Firefighters, start the singing!"],
        ["Put on your boots and helmet too,", "Zip your jacket, red and blue!", "Slide down the pole, whee, whee, whee,", "Firefighter Dad and me!"],
        ["Firefighters, here we come,", "Wee-oo, wee-oo, run, run, run!", "Firefighters, brave and true,", "Helping out the whole town through!"],
        ["Jump in the truck and drive so fast,", "Honk, honk, honk as we zoom past!", "Turn the wheel, the lights go flash,", "Down the street we dash, dash, dash!"],
        ["Climb the ladder, step by step,", "Up we go with lots of pep!", "Point the hose and spray, spray, spray,", "Splash the fire all away!"],
        ["Grandpa rings the shiny bell,", "Ding, ding, ding, he rings it well!", "Mom says stop, drop and roll,", "Safety first, that's our goal!"],
        ["Biscuit is a fire pup,", "Woof, woof, woof, he's sitting up!", "Kitty's safe, the fire's out,", "Hip hooray, let's give a shout!"],
        ["Boots and ladder, hose and truck,", "Brave firefighters, wish us luck!", "Back to the station, job well done,", "Bye-bye, friends, that was fun!"])),

    "Choo Choo Train": (("fast happy country pop, chugging train beat, harmonica, banjo, acoustic guitar, loud hand claps, train whistle", 136, F), song(
        ["All aboard, the train is here!", "Choo, choo, choo, let's give a cheer!"],
        ["Get your ticket, show it here,", "Find a seat, the way is clear!", "Wave goodbye from the window high,", "Bye, bye, station, wave goodbye!"],
        ["Choo choo train, chugga, chugga, choo,", "Roll your arms like the wheels do!", "Choo choo train, toot, toot, toot,", "Pull the whistle, toot, toot, toot!"],
        ["Up the hill, we chug so slow,", "I think I can, I can, let's go!", "Down the hill, we zoom so fast,", "Wheee, the trees go flying past!"],
        ["Through the tunnel, dark, dark, dark,", "Hide your eyes, then look, a spark!", "Out the tunnel, peek, hello!", "Sunshine, sunshine, on we go!"],
        ["Conductor Grandpa checks the time,", "Tick, tock, tick, we're right on time!", "Dad and Mo do the conga line,", "Chugga, chugga, feeling fine!"],
        ["Biscuit's ears flap in the breeze,", "Woof, woof, woof, past the trees!", "Zara counts the cows go by,", "One, two, three, wave hi, hi, hi!"],
        ["Up the hill and through the dark,", "Past the farm and past the park!", "Here's the station, end of the line,", "Bye-bye, friends, this ride was fine!"])),

    "Dig Dig Diggers": (("stomping rock pop, heavy drums, crunchy guitars, construction clanks, loud hand claps, hey shouts", 132, M), song(
        ["Hard hats on, it's building day!", "Diggers, dumpers, on our way!"],
        ["Dig, dig, dig with the big digger,", "Scoop the dirt and make it bigger!", "Scoop it up and dump it down,", "Biggest digger in the town!"],
        ["Dig, dig, diggers, dig all day,", "Beep, beep, beep, get out the way!", "Build, build, build it up so high,", "Build it right up to the sky!"],
        ["Bang, bang, bang with the hammer,", "Clang, clang, clang, what a clamor!", "Saw the wood, zig, zig, zag,", "Carry bricks in a big brown bag!"],
        ["Dumper truck goes rumble, rumble,", "Rocks go tumble, tumble, tumble!", "Tip it up and pour it out,", "Push the wheelbarrow round about!"],
        ["Grandpa lifts the heavy beam,", "Mom and Dad, the building team!", "Crane goes up and crane goes down,", "Lift it high above the town!"],
        ["Biscuit digs a doggy hole,", "Woof, woof, woof, he found a bowl!", "Mo and Zara stack the blocks,", "One, two, three, and tick, tock, tock!"],
        ["Dig and hammer, saw and build,", "A brand new house, we're all so thrilled!", "Hard hats off, the work is done,", "Bye-bye, friends, that was fun!"])),

    "Stretch Like Animals": (("upbeat feel good pop, bouncy drums, ukulele, whistling, bright synths, loud hand claps", 128, F), song(
        ["Roll out your mat, it's stretching time!", "Stretch like animals, feeling fine!"],
        ["Stand up tall like a tree so tall,", "Arms up high and do not fall!", "Sway, sway, sway in the breeze,", "Tall like a tree with happy leaves!"],
        ["Stretch, stretch, stretch like animals,", "Bend and twist and wiggle all!", "Stretch, stretch, breathe in deep,", "Breathe out slow and take a peek!"],
        ["Be a cat and arch your back,", "Meow, meow, meow, then step back!", "Be a dog and stretch out long,", "Woof, woof, woof, so very strong!"],
        ["Be a frog and squat down low,", "Ribbit, ribbit, jump and go!", "Be a butterfly, flap, flap, flap,", "Fly around and give a clap!"],
        ["Be a star and stretch out wide,", "Arms and legs on every side!", "Be a flamingo on one leg,", "Wobble, wobble, like a peg!"],
        ["Biscuit does a doggy bow,", "Down, down, down, he shows us how!", "Grandpa stretches, reach, reach, reach,", "Like a starfish on the beach!"],
        ["Tree and cat and frog and star,", "Look how strong and tall you are!", "Breathe in, breathe out, the stretch is done,", "Bye-bye, friends, that was fun!"])),

    "Paint a Rainbow": (("bright bubbly pop, glockenspiel, piano, plucky strings, bouncy drums, loud hand claps", 132, F), song(
        ["Grab a brush, let's paint today!", "Colors, colors, hip hooray!"],
        ["Dip the brush in red, red, red,", "Paint an apple, Zara said!", "Swish, swish, swish, from side to side,", "Paint a rainbow big and wide!"],
        ["Paint a rainbow, paint it bright,", "Red and orange, yellow light!", "Green and blue and purple too,", "Paint a rainbow just for you!"],
        ["Yellow, yellow, paint the sun,", "Circle, circle, round and fun!", "Orange, orange, a big orange cat,", "Paint his tail and paint his hat!"],
        ["Green, green, green, the grass and tree,", "Paint a leaf for you and me!", "Blue, blue, blue, the sky and sea,", "Splash, splash, splash, a fish swims free!"],
        ["Purple, purple, paint a flower,", "Dad paints for a whole hour!", "Mix the colors, round and round,", "Look what color Mom just found!"],
        ["Biscuit steps in paint, oh no!", "Paw prints, paw prints, row by row!", "Grandpa laughs, it looks so neat,", "Paw print art with doggy feet!"],
        ["Red and yellow, green and blue,", "Purple, orange, pink there too!", "Hang it up, our art is done,", "Bye-bye, friends, that was fun!"])),

    "Penguin Waddle": (("fast cool funk pop, bouncy bass, brass, xylophone, snappy drums, loud hand claps", 130, M), song(
        ["Brr, brr, brr, it's cold today!", "Penguins, penguins, come and play!"],
        ["Waddle, waddle, side to side,", "Penguin steps, so small and wide!", "Flap your flippers, flap, flap, flap,", "Waddle round and give a clap!"],
        ["Penguin waddle, waddle, waddle,", "Wiggle like a penguin model!", "Penguin waddle, slide on ice,", "Wheee, the penguins slide so nice!"],
        ["Slide on your tummy, whoosh, whoosh, whoosh,", "Down the snow hill, push, push, push!", "Splash into the water, swim, swim, swim,", "Catch a fishy, what a swim!"],
        ["Shiver, shiver, brr, so cold,", "Huddle up, so warm, I'm told!", "Snuggle close with all your friends,", "Penguin hugs that never end!"],
        ["Dad the penguin dives so deep,", "Mom the penguin, jump and leap!", "Grandpa penguin, slow and old,", "Waddles round in all the cold!"],
        ["Biscuit slides across the ice,", "Woof, woof, woof, he spins so nice!", "Mo and Zara build with snow,", "Snowball, snowball, here we go!"],
        ["Waddle, slide and swim and hug,", "Snuggle warm like a cozy rug!", "Wave your flipper, the day is done,", "Bye-bye, friends, that was fun!"])),

    "Plant a Little Seed": (("happy folk pop, acoustic guitar, ukulele, glockenspiel, bouncy drums, loud hand claps", 128, F), song(
        ["Grab your watering can and spade!", "Let's plant a garden in the shade!"],
        ["Dig a little hole, dig, dig, dig,", "Not too small and not too big!", "Drop the seed in, one, two, three,", "Cover it up, as snug as can be!"],
        ["Plant a little seed and watch it grow,", "Sun up high and rain below!", "Grow, grow, grow, up to the sky,", "Little seed is growing high!"],
        ["Water, water, sprinkle, sprinkle,", "Little raindrops, twinkle, twinkle!", "Sunshine, sunshine, warm and bright,", "Growing, growing, day and night!"],
        ["Pop, a little shoot comes out,", "Two green leaves begin to sprout!", "Stretch up tall, a little more,", "Taller than it was before!"],
        ["Mom picks apples from the tree,", "Dad picks carrots, one, two, three!", "Grandpa digs potatoes round,", "Pull them up from underground!"],
        ["Biscuit digs a hole, oh my!", "Woof, woof, woof, the dirt goes high!", "Zara smells a big red rose,", "Sniff, sniff, sniff, it tickles her nose!"],
        ["Dig and plant and water too,", "Sunshine helps it grow up too!", "Look, a flower, our job is done,", "Bye-bye, friends, that was fun!"])),

    "Story Time": (("bouncy jazzy pop, walking bass, piano, brushed drums, finger snaps, loud hand claps", 126, M), song(
        ["Shh, shh, shh, it's story time!", "Open a book and read a rhyme!"],
        ["Pick a book from the shelf so high,", "Stand on tiptoes, reach the sky!", "Open the cover, turn the page,", "Story time for every age!"],
        ["Story time, story time, read with me,", "Turn the page and you will see!", "Story time, story time, read a book,", "Come on, everybody, take a look!"],
        ["Once upon a time, a dragon flew,", "Flap your wings and fly up too!", "Roar, roar, roar, the dragon said,", "Then he flew back home to bed!"],
        ["A little mouse went squeak, squeak, squeak,", "Tiptoe, tiptoe, take a peek!", "The big cat came, meow, meow,", "Run, little mouse, run, run now!"],
        ["Grandpa reads in a funny voice,", "Mom and Dad, they both rejoice!", "Laugh out loud, ha, ha, ha, ha,", "What a story, oh la la!"],
        ["Biscuit sits and listens too,", "Woof, woof, woof, the end, it's true!", "Mo and Zara close the book,", "What a lovely little book!"],
        ["Dragons, mice and kitty cats,", "Funny stories, hats and bats!", "Close the book, the story's done,", "Bye-bye, friends, that was fun!"])),

    "Market Day": (("fast latin pop, congas, bongos, bright trumpets, acoustic guitar, loud hand claps", 132, F), song(
        ["Grab your basket, it's market day!", "Buy some yummy things, hooray!"],
        ["Apples, apples, red and round,", "Best apples in the town!", "Pick them up and put them in,", "One, two, three, let's all spin!"],
        ["Market day, market day, shop, shop, shop,", "Fill the basket to the top!", "Market day, market day, hip hooray,", "Dance around on market day!"],
        ["Bananas, bananas, long and yellow,", "Peel one for a hungry fellow!", "Carrots, carrots, crunch, crunch, crunch,", "Yummy carrots for my lunch!"],
        ["Bread so warm, sniff, sniff, mmm,", "Fresh baked bread, yum, yum, yum!", "Cheese and milk and eggs so white,", "Carry them home, hold on tight!"],
        ["Dad pays with a coin, clink, clink,", "Mom picks flowers, purple and pink!", "Grandpa rings the market bell,", "Ding, ding, ding, he rings it well!"],
        ["Biscuit sniffs a sausage treat,", "Woof, woof, woof, so good to eat!", "Mo and Zara push the cart,", "Market shopping, what an art!"],
        ["Apples, carrots, bread and cheese,", "Pretty flowers, if you please!", "Basket's full, the shopping's done,", "Bye-bye, friends, that was fun!"])),

    "Pumpkin Patch": (("fast hoedown country pop, fiddle, banjo, stomping drums, acoustic guitar, loud hand claps", 136, M), song(
        ["Hop on the hay ride, here we go!", "To the pumpkin patch, yee-haw, hello!"],
        ["Bumpy, bumpy, the hay ride goes,", "Bounce, bounce, bounce, from head to toes!", "Hold on tight and wave hello,", "Bumpy hay ride, here we go!"],
        ["Pumpkin patch, pumpkin patch, orange and round,", "Pick a pumpkin from the ground!", "Pumpkin patch, pumpkin patch, roll it along,", "Sing our happy pumpkin song!"],
        ["Find a pumpkin, big and fat,", "Too heavy, too heavy, look at that!", "Push and pull with all your might,", "Roll it home, hold on tight!"],
        ["Rake the leaves into a pile,", "Jump in the leaves and laugh a while!", "Crunch, crunch, crunch beneath your feet,", "Autumn leaves are such a treat!"],
        ["Scarecrow Grandpa flops around,", "Floppy, floppy, to the ground!", "Mom and Dad do a square dance spin,", "Do-si-do and spin again!"],
        ["Biscuit chases a falling leaf,", "Woof, woof, woof, oh, good grief!", "Mo and Zara pick apples too,", "One for me and one for you!"],
        ["Hay ride, pumpkins, leaves that fall,", "Autumn fun for one and all!", "Wave goodbye, the patch is done,", "Bye-bye, friends, that was fun!"])),

    "Fairy Garden": (("magical sparkly dance pop, harp, glockenspiel, twinkly synths, bouncy drums, loud hand claps", 130, F), song(
        ["Sprinkle, sprinkle, fairy dust!", "To the fairy garden, come with us!"],
        ["Flutter, flutter, fairy wings,", "Fly around and see the things!", "Up and down and round about,", "Fairy wings go in and out!"],
        ["Fairy garden, sparkle, shine,", "Twirl around, you're doing fine!", "Fairy garden, magic, magic,", "Wave your wand, it's fantastic!"],
        ["Wave your wand and make a wish,", "Swish, swish, swish, swish, swish, swish!", "Turn around, what do you see?", "A sparkly fairy, look, it's me!"],
        ["Tiny mushrooms, red and white,", "Tiptoe, tiptoe, out of sight!", "Fireflies glow, blink, blink, blink,", "Glowing yellow, purple, pink!"],
        ["Mom the fairy queen so tall,", "Dad the fairy king of all!", "Grandpa wizard, magic hat,", "Turns a toad into a cat!"],
        ["Biscuit chases butterflies,", "Woof, woof, woof, oh my, oh my!", "Mo and Zara dance and twirl,", "Fairy dancing, spin and whirl!"],
        ["Wings and wands and fairy light,", "Sparkle, sparkle, oh so bright!", "Fairies sleep, the magic's done,", "Bye-bye, friends, that was fun!"])),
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

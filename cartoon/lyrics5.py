"""Songs for videos 31-42 (all fast). Writes videos/2026-12-06 - <Title>/{lyrics,style,seconds}.txt

    python cartoon/lyrics5.py          (never overwrites a folder that already has a song)
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATE = "2026-12-06"
F = "clear warm friendly female lead vocal"
M = "warm friendly male lead vocal with a big smile"
STYLE = ("children's song, {sound}, major key, {bpm} bpm, fast tempo, loud powerful mix, {voice}, energetic and excited, "
         "clear pronunciation of every word, kids choir shouts along on the chorus, happy, fun, professional studio production")


def song(intro, v1, chorus, v2, v3, v4, v5, outro):
    parts = [("Intro", intro), ("Verse 1", v1), ("Chorus", chorus), ("Verse 2", v2), ("Verse 3", v3), ("Chorus", chorus),
             ("Verse 4", v4), ("Verse 5", v5), ("Chorus", chorus), ("Outro", outro)]
    return "\n\n".join(f"[{h}]\n" + "\n".join(ls) for h, ls in parts) + "\n"


SONGS = {
    "Pirate Party": (("fast sea shanty pop, stomping drums, accordion, fiddle, loud hand claps, hey shouts", 132, M), song(
        ["Ahoy, ahoy, it's pirate day!", "Grab your hats and sail away!"],
        ["Pull the rope and raise the sail,", "Wiggle like a happy whale!", "Turn the wheel, left and right,", "Hold on, mateys, hold on tight!"],
        ["Yo ho, yo ho, the pirates go,", "Stomp your feet and row, row, row!", "Yo ho, yo ho, the pirates go,", "Shout ahoy from head to toe!"],
        ["Look, look, through the telescope,", "I see an island, yes, I hope!", "Mo looks left and Zara right,", "Land ahoy, what a sight!"],
        ["Dig, dig, dig in the sand,", "A treasure map is in my hand!", "X marks the spot, dig some more,", "Gold and jewels, what a score!"],
        ["Dad the captain shouts, ahoy!", "Swing your sword, oh boy, oh boy!", "Grandpa does a pirate jig,", "Hop and spin, a dance so big!"],
        ["Biscuit is a pirate pup,", "Woof, woof, woof, he's jumping up!", "Parrot squawks, hello, hello,", "Wave your hook and off we go!"],
        ["Sail and dig for treasure gold,", "Pirate fun, so brave and bold!", "Wave goodbye from sea to shore,", "Bye-bye, friends, ahoy once more!"])),

    "Let's Make Music": (("high energy pop rock band, big drums, electric guitars, trumpet stabs, piano, loud hand claps", 136, F), song(
        ["Hey, hey, are you ready to play?", "Let's make music loud today!"],
        ["Bang the drum, boom, boom, boom,", "Hear it echo round the room!", "Faster, faster, bang, bang, bang,", "Mo is drumming with the gang!"],
        ["Make some music, make some noise,", "Clap your hands, girls and boys!", "Make some music, loud and proud,", "Jump and sing it, shout it loud!"],
        ["Strum the guitar, strum, strum, strum,", "Zara plays and here we come!", "Rock and roll and jump up high,", "Guitar music to the sky!"],
        ["Toot the trumpet, toot, toot, toot,", "Dad plays loud, it's such a hoot!", "Puff your cheeks and blow it strong,", "Toot along to every song!"],
        ["Tap the piano, plink, plink, plink,", "Grandpa plays it, wink, wink, wink!", "High notes, low notes, up and down,", "Best piano in the town!"],
        ["Shake the maracas, chicka, chick,", "Mom shakes slow and Mo shakes quick!", "Biscuit howls a doggy tune,", "Howl, howl, howl, up to the moon!"],
        ["Drums and guitar, trumpet too,", "Piano, maracas, just for you!", "Take a bow, the show is done,", "Bye-bye, friends, that was fun!"])),

    "Superhero Me": (("epic superhero rock anthem, driving drums, power guitars, big brass, heroic synths, loud hand claps", 138, M), song(
        ["Put on your cape and mask, let's go!", "Superhero time, hello, hello!"],
        ["Fly like a hero, up so high,", "Zoom, zoom, zoom across the sky!", "Arms out wide and off we soar,", "Over clouds and back once more!"],
        ["Super, super, superhero me,", "Strong and kind as I can be!", "Super, super, help a friend,", "Heroes help until the end!"],
        ["Show your muscles, strong and tough,", "Lift the box, it's heavy stuff!", "Push and pull with all your might,", "Superhero, strong and bright!"],
        ["Kitty's stuck up in a tree,", "Super Zara, set her free!", "Climb up high and hold her near,", "Hooray, hooray, the hero's here!"],
        ["Run so fast, a super dash,", "Faster, faster, in a flash!", "Jump the puddle, splash, splash, splash,", "Super speed, a super dash!"],
        ["Super Biscuit, super pup,", "Woof, woof, woof, he's flying up!", "Super Grandpa, super Dad,", "Helping out makes us all glad!"],
        ["Fly and lift and climb and run,", "Being a hero is so much fun!", "Kind and brave, that's you and me,", "Bye-bye, friends, superhero me!"])),

    "Camping Trip": (("fast happy bluegrass country, banjo, fiddle, acoustic guitar, foot stomps, loud hand claps", 140, F), song(
        ["Pack your bags, it's camping day!", "Into the woods, hip hip hooray!"],
        ["Hike, hike, hike up the hill,", "March together, never still!", "Left, right, left, right, go,", "Up the mountain, down we go!"],
        ["Camping, camping, under the trees,", "Hear the birds and feel the breeze!", "Camping, camping, oh so fun,", "Camping out with everyone!"],
        ["Build the tent, bang, bang, bang,", "Hammer, hammer, clang, clang, clang!", "Pull it tight and stand it tall,", "The coziest home of all!"],
        ["Catch a fish down by the stream,", "Reel it in, a fishing dream!", "Splash, splash, the fish jumps high,", "Back it goes, oh my, oh my!"],
        ["Light the campfire, warm and bright,", "Toast marshmallows, what a night!", "Hoot, hoot, hoot, the owl says hi,", "Count the stars up in the sky!"],
        ["Shine your flashlight, look around,", "Biscuit sniffs along the ground!", "Crunch, crunch, crunch, a little sound,", "Hello, bunny, hop around!"],
        ["Hike and fish and campfire light,", "Stars are twinkling, oh so bright!", "Snuggle up, the day is done,", "Bye-bye, friends, camping fun!"])),

    "Fun at the Fair": (("fast carnival electro swing, brass band, fairground organ, bouncy drums, loud hand claps", 128, F), song(
        ["Roll up, roll up, the fair is here!", "Rides and games and lots of cheer!"],
        ["Round and round the carousel,", "Up and down, we ride so well!", "Gallop, gallop, hold on tight,", "Spinning horses, what a sight!"],
        ["Fun at the fair, fun at the fair,", "Hands up high and wave in the air!", "Fun at the fair, round we go,", "Faster, faster, don't go slow!"],
        ["Bumper cars go bump, bump, bump,", "Turn the wheel and thump, thump, thump!", "Beep, beep, beep, out of the way,", "Bumper cars are fun to play!"],
        ["Up the big wheel, way up high,", "Look, we're nearly in the sky!", "Look down low and wave, hi, hi!", "Round and round, oh my, oh my!"],
        ["Throw the ball, knock the cans down,", "Dad's the best one in the town!", "Win a teddy, big and brown,", "Zara wears a golden crown!"],
        ["Candy floss, so pink and sweet,", "Popcorn, popcorn, what a treat!", "Biscuit spins, a doggy dance,", "Woof, woof, give him a chance!"],
        ["Carousel and bumper cars,", "Big wheel spinning to the stars!", "Thank you, fair, we had a ball,", "Bye-bye, friends, bye-bye, all!"])),

    "Castle Adventure": (("royal fanfare pop, bright trumpets, timpani, marching snare, bright strings, loud hand claps", 130, M), song(
        ["Trumpets play, the gates are wide!", "Welcome to the castle, step inside!"],
        ["Knights march in, one, two, three,", "Shiny armor, look at me!", "Hold your shield up, stand up tall,", "Brave Sir Mo, the best of all!"],
        ["In the castle, dance and sing,", "Bow to the queen and bow to the king!", "In the castle, spin around,", "Royal fun, jump off the ground!"],
        ["Princess Zara waves hello,", "Twirl and curtsy, on we go!", "Royal wave from side to side,", "Spin around with royal pride!"],
        ["King Grandpa sits upon his throne,", "Clap, clap, clap, a royal tone!", "Queen Mom waves her royal hand,", "The best queen in all the land!"],
        ["Here's a dragon, roar, roar, roar!", "A friendly dragon, nothing more!", "Flap your wings and fly so high,", "Dragon dancing in the sky!"],
        ["Dad the jester, silly face,", "Juggles balls all over the place!", "Biscuit bows, a royal pup,", "Woof, woof, woof, he sits right up!"],
        ["Knights and princess, king and queen,", "The best castle ever seen!", "Wave goodbye, the drawbridge down,", "Bye-bye, friends, from castle town!"])),

    "Splash in the Pool": (("fast surf rock pop, twangy electric guitars, punchy drums, ukulele, loud hand claps", 140, F), song(
        ["Sun is hot, the pool is blue!", "Jump right in, me and you!"],
        ["Kick your legs, kick, kick, kick,", "Splashing water, quick, quick, quick!", "Kick and kick from wall to wall,", "Mo's the fastest kick of all!"],
        ["Splash, splash, in the pool,", "Swimming, swimming, nice and cool!", "Splash, splash, one, two, three,", "Jump right in and swim with me!"],
        ["Arms go round, swim, swim, swim,", "Zara swims with a happy grin!", "Blow some bubbles, bubble, pop,", "Swim and swim and never stop!"],
        ["Float on your back, look at the sky,", "Clouds are floating way up high!", "Arms out wide just like a star,", "Floating, floating, there you are!"],
        ["Climb the ladder, one, two, three,", "Down the slide, whee, whee, whee!", "Hit the water, splash, hooray,", "Climb again and slide all day!"],
        ["Biscuit paddles, paddles too,", "Woof, woof, woof, a splash for you!", "Grandpa claps from his big chair,", "Splashing, splashing everywhere!"],
        ["Kick and swim and float and slide,", "Pool day fun, so big and wide!", "Wrap your towel, the day is through,", "Bye-bye, friends, we'll swim with you!"])),

    "Toys Come Alive": (("bouncy electro pop, toy piano, music box, synth bass, punchy drums, chiptune bleeps, loud hand claps", 128, F), song(
        ["When the shop is closed at night,", "Toys wake up, oh what a sight!"],
        ["Robot walks, beep, boop, beep,", "Robot wakes up from his sleep!", "Arms go up and arms go down,", "Robot dancing round and round!"],
        ["Toys come alive, toys come alive,", "Jump and dance and give a high five!", "Toys come alive, one, two, three,", "Dance all night with me!"],
        ["Teddy bear gives a big bear hug,", "Squeeze, squeeze, snug as a bug!", "Teddy spins around and bows,", "Clap for Teddy, wow, wow, wow!"],
        ["Choo, choo, here comes the train,", "Round the track and back again!", "Toot, toot, all aboard, let's go,", "Faster, faster, never slow!"],
        ["Toy soldier marching left and right,", "Drum, drum, drum, with all his might!", "Ballerina on her toes,", "Spin and spin and round she goes!"],
        ["Jack in the box, turn and turn,", "Pop! He jumps, now it's your turn!", "Biscuit barks, woof, woof, hooray,", "Freeze, toys, it's a brand new day!"],
        ["Robot, teddy, choo, choo train,", "Soldiers, dancers, once again!", "Back to sleep, the night is through,", "Bye-bye, friends, the toys love you!"])),

    "Sports Day": (("stadium rock anthem, stomp stomp clap beat, big drums, electric guitars, crowd chants, whistle", 134, M), song(
        ["On your marks, get set, go!", "Sports day fun, let's go, go, go!"],
        ["Kick the ball into the goal,", "Watch it fly and watch it roll!", "Score, score, we did it, yay!", "Kick the ball, it's sports day!"],
        ["Run, run, run, as fast as you can,", "Jump, jump, jump, yes, we can!", "Sports day, sports day, hip hooray,", "Everybody wins today!"],
        ["Bounce the basketball, bounce, bounce, bounce,", "Jump up high and shoot, it counts!", "Swish, it's in, the crowd goes wild,", "Zara is a happy child!"],
        ["Ready for the running race,", "Run, run, run, a speedy pace!", "Mo is fast and Dad is too,", "Over the line, hooray for you!"],
        ["Skip the rope, jump, jump, jump,", "Land on your feet, thump, thump, thump!", "One, two, three, four, five,", "Skipping makes me feel alive!"],
        ["Tug of war, pull, pull, pull,", "Heave ho, heave ho, pull, pull, pull!", "Biscuit pulls, woof, woof, hey,", "Biscuit's team has won the day!"],
        ["Kick and bounce and run and jump,", "Skip the rope and thump, thump, thump!", "Medals for the whole team too,", "Bye-bye, friends, well done, you!"])),

    "Busy Little Bugs": (("funky disco pop, slap bass, wah guitar, disco strings, four on the floor drums, loud hand claps", 128, F), song(
        ["In the garden, what's that sound?", "Busy bugs are all around!"],
        ["Buzz, buzz, buzz, the busy bee,", "Flying flower to flower, see!", "Buzz up high and buzz down low,", "Buzzing, buzzing, off we go!"],
        ["Busy little bugs, wiggle, wiggle,", "Busy little bugs, giggle, giggle!", "Crawl and fly and hop around,", "Busy bugs all over the ground!"],
        ["Butterfly with wings so bright,", "Flap, flap, flap, a pretty sight!", "Red and yellow, pink and blue,", "Butterfly, I'll fly with you!"],
        ["Grasshopper hops, hop, hop, hop,", "Jumping high, he cannot stop!", "Boing, boing, over a tree,", "Hop, hop, hop along with me!"],
        ["Little ants march in a row,", "Carry, carry, here we go!", "Heavy crumbs up on their back,", "March, march, march along the track!"],
        ["Spider climbs up, climb, climb, climb,", "Spinning webs, one at a time!", "Ladybug with spots so red,", "Lands right on Biscuit's head!"],
        ["Bees and butterflies and ants,", "Wiggle in your happy dance!", "Ladybugs and spiders too,", "Bye-bye, friends, the bugs love you!"])),

    "Let's Bake a Cake": (("fast bouncy swing pop, boogie piano, horns, walking bass, finger snaps, loud hand claps", 136, M), song(
        ["Aprons on, it's time to bake!", "Let's make a birthday cake!"],
        ["Crack the eggs, crack, crack, crack,", "Into the bowl, no going back!", "Pour the milk, glug, glug, glug,", "Sugar's sweet, give Mom a hug!"],
        ["Stir it, stir it, round and round,", "Mix it, mix it, up and down!", "Bake a cake, bake a cake,", "Yummy, yummy cake we make!"],
        ["Stir the batter, faster, go,", "Round and round, not too slow!", "Oops, a splash, it's on my nose!", "Flour on my head and toes!"],
        ["Into the oven, hot, hot, hot,", "Wait and wait, a lot, a lot!", "Tick tock, tick tock, the timer's on,", "Ding! The cake is ready, come on!"],
        ["Frosting on, spread, spread, spread,", "Pink and blue and yellow, red!", "Sprinkles, sprinkles, shake, shake, shake,", "Rainbow sprinkles on the cake!"],
        ["Light the candles, one, two, three,", "Make a wish and blow with me!", "Biscuit wants a little bite,", "Woof, woof, woof, the cake's just right!"],
        ["Crack and pour and stir and bake,", "Sprinkle, sprinkle on the cake!", "Happy birthday, eat a slice,", "Bye-bye, friends, the cake is nice!"])),

    "Shake It Out": (("high energy kids workout dance pop, four on the floor kick, big synths, loud hand claps, whistle", 130, F), song(
        ["Stand up tall and stretch up high!", "Shake it out and touch the sky!"],
        ["Shake your hands, shake, shake, shake,", "Shake them like a wobbly snake!", "Shake them high and shake them low,", "Shake, shake, shake from head to toe!"],
        ["Shake it out, shake it out,", "Jump around and give a shout!", "Shake it out, one, two, three,", "Wiggle, wiggle, dance with me!"],
        ["Jumping jacks, one, two, three, four,", "Jump, jump, jump and jump some more!", "Arms go out and legs go wide,", "Jumping jacks from side to side!"],
        ["Twist your body left and right,", "Twist and twist with all your might!", "Spin around and touch your toes,", "Wiggle, wiggle, wiggle your nose!"],
        ["Run in place, go, go, go,", "Faster, faster, don't go slow!", "Stomp your feet, stomp, stomp, stomp,", "Like a dino, stomp and chomp!"],
        ["Biscuit shakes and wags his tail,", "Grandpa jumps, he doesn't fail!", "Mom and Dad squat down low,", "Pop up high and here we go!"],
        ["Shake and jump and twist and run,", "Moving, grooving, so much fun!", "Breathe in, breathe out, nice and slow,", "Bye-bye, friends, high five, let's go!"])),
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

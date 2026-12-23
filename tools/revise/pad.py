# (id, letter, text added before the final mark) longer wrong answers; "=" replaces the whole choice
P=[l.split('|') for l in '''T1.RW1.5|B| and has rehearsed for nothing
T1.RW1.7|A| and survive without any rain
T1.RW1.13|B|, with the largest difference in year 3
T1.RW1.16|C| after the tagged males had settled
T1.RW1.27|A| and were less vivid than the synthetic pigment from Berlin
T1.RW2.6|A| by reducing them to columns of figures
T1.RW2.12|D|, a gain more than three times as large as the gain in tern pairs
T1.RW2.15|A|, and could not have been written any later
T1.RW2.26|B|, a state that some birds in the study kept up for 13 hours
T2.RW1.6|C| and to speak in his defense
T2.RW1.11|B|=“my mother's garden, wild now, has crept up to the porch and put its hand against the door,”
T2.RW1.12|A| and described such terms as important to how members of their families are related to one another
T2.RW1.13|C|, and so did pine seeds, which had the highest rate of all
T2.RW1.14|B|, from about 41 minutes before it to about 12 minutes before it
T2.RW1.15|C|, even after soot levels rose
T2.RW1.16|B| unless those libraries also lend tools
T2.RW1.27|D|, which occurred about 700 million years ago
T2.RW2.11|C|, as octopuses in the wild often do
T2.RW2.12|B|, and the percentage for each population was higher at 25°C than it was at 5°C
T2.RW2.13|C|, though in each region by no more than 7 percentage points
T2.RW2.14|A| and hunted them to extinction
T3.RW1.5|C| in every case
T3.RW1.7|B| when a fee is charged
T3.RW1.8|C| to someone who will sail it
T3.RW1.9|D| typically do
T3.RW1.10|B|, and they visited young sunflowers more often than they visited mature sunflowers in the same field
T3.RW1.12|B|, while pigeon guillemots, which feed in deep water, dove 12 times per hour at each of the two sites
T3.RW1.14|C| and had to be replaced from the quarry
T3.RW1.27|A|, eight years after Tycho died and left him his precise records
T3.RW2.5|C| by pointing to the work's borders
T3.RW2.8|B| and impressed his audiences
T3.RW2.12|D| nearby
T3.RW2.13|C|, and a larger share of speakers that age used it than speakers of any other age did
T3.RW2.15|D|, after the pigment had reached the Netherlands
T3.RW2.26|C| than other students did, with the largest benefit going to students from homes with few books
T4.RW1.6|B| in his first week there
T4.RW1.7|A| because tone matters more than length
T4.RW1.8|B| and the river path has been paved
T4.RW1.10|B|, and nearly all of them said that older residents knew it best
T4.RW1.12|B|, even though it was larger than two of the other sites
T4.RW1.13|C| and communicate with the lowest sounds
T4.RW1.14|A| even when they were traveling somewhere else
T4.RW1.15|C| and therefore lose more of the water in their bodies
T4.RW1.27|A|, which the study left out
T4.RW2.5|B| among the rich
T4.RW2.8|C| about how she had lived for so long
T4.RW2.13|A|, and formula A had the fewest cracks in both cases
T4.RW2.14|C|, since both groups did better than the bees that watched nothing
T4.RW2.25|A| and had gills, scales, a flexible neck, and sturdy fins
T4.RW2.26|C|, because Everest's base sits on the high Tibetan Plateau while Mauna Kea's lies on the ocean floor
T5.RW1.5|B| and why the other one failed
T5.RW1.6|C| in Australia
T5.RW1.7|B| than others
T5.RW1.11|A|=“He worked harder than any of us. I watched him study at the kitchen table every night for four years, and I used to fall asleep to the sound of him turning pages.”
T5.RW1.12|A|, even though species B comes from much colder water
T5.RW1.15|D| spoken long ago
T5.RW2.5|B| when his neighbors repeat it
T5.RW2.6|D| decades ago in Illinois
T5.RW2.9|A| by the time it appeared
T5.RW2.11|B|, and they were also more likely to interrupt those speakers before they finished
T5.RW2.12|D|, while the fields with no cover crop lost about 25 kilograms, the most of any clay fields
T5.RW2.13|C|, the highest frequency in the table
T5.RW2.15|C| in the chronicle
T5.RW2.25|B| there
T5.RW2.26|B|, and the researchers studied 28 of them in 2016'''.split('\n')]

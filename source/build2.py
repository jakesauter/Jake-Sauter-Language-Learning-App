import json
import sys
import os

from phrases import PHRASES
from tsn import TSN
from parse_batch import parse


def tokens(rows, sure = False):

    out = []

    for r in rows:
        t = {"hz": r[0], "rom": r[1], "refs": list(r[2])}
        if sure:
            t["sure"] = r[3] if len(r) > 3 else True
        out.append(t)

    return out


lines = lambda f: [l.strip() for l in open(f, encoding = "utf-8") if l.strip()]

data = []

for p, t, g in zip(PHRASES, TSN, lines("google_yue.txt")):

    data.append({
        "cat": p["cat"], "en": p["en"], "gloss": p["gloss"],
        "yue": tokens(p["yue"]), "cmn": tokens(p["cmn"]), "tsn": tokens(t["tsn"], sure = True),
        "tip": p["tip"], "tsn_tip": t["tip"], "g_yue": g,
    })

for e, gy, gc in zip(parse("batch2.txt"), lines("google2_yue.txt"), lines("google2_cmn.txt")):

    e["g_yue"], e["g_cmn"] = gy, gc
    data.append(e)

en3 = lines("batches/batch3_en.txt")
gy3 = dict(zip(en3, lines("batches/batch3_yue.txt")))
gc3 = dict(zip(en3, lines("batches/batch3_cmn.txt")))

for part in "abcd":
    for e in parse(f"batches/batch3{part}.txt"):
        e["g_yue"], e["g_cmn"] = gy3[e["en"]], gc3[e["en"]]
        data.append(e)

data += parse("batches/batch4a.txt")

from parse_batch import eu_tokens

EU = {}
for part in "abc":
    cur = None
    for line in open(f"eu/{part}.txt", encoding = "utf-8"):
        line = line.rstrip("\n")
        if line.startswith("#"):
            cur = int(line[1:]); EU[cur] = {}
        elif line[:3] in ("s: ", "f: ", "d: "):
            EU[cur][{"s": "es", "f": "fr", "d": "de"}[line[0]]] = eu_tokens(line[3:])

assert len(data) == 329 and sorted(EU) == list(range(329)), (len(data), len(EU))
for i, p in enumerate(data):
    p.update(EU[i])

data += parse("batches/jokes.txt")
data += parse("batches/daily.txt")
data += parse("batches/reels.txt")

en6 = lines("batches/batch6_en.txt")
gy6 = dict(zip(en6, lines("batches/batch6_yue.txt")))
gc6 = dict(zip(en6, lines("batches/batch6_cmn.txt")))
for e in json.load(open("batches/batch6_cards.json", encoding = "utf-8")):
    e["g_yue"], e["g_cmn"] = gy6[e["en"]], gc6[e["en"]]
    data.append(e)

en5 = lines("batches/batch5_en.txt")
gy5 = dict(zip(en5, lines("batches/batch5_yue.txt")))
gc5 = dict(zip(en5, lines("batches/batch5_cmn.txt")))
for part in "ab":
    for e in parse(f"batches/batch5{part}.txt"):
        e["g_yue"], e["g_cmn"] = gy5[e["en"]], gc5[e["en"]]
        data.append(e)

data += parse("batches/foods.txt")   # "Food Words" sorts last, so the numbers in me/*.txt stay put
data += parse("batches/momtalk.txt")   # "Mom Talk" after it, for the same reason
data += parse("batches/eatingout.txt")   # "Eating Out" last, same reason
data += parse("batches/colors.txt")   # "Colors" after it, same reason
data += parse("batches/shopwords.txt")   # more "Shopping" cards (buy/sell/this one/that one); later me/*.txt numbers moved up by 4
data += parse("batches/herbshop.txt")   # "Herbal Shop" conversation, last topic so me/*.txt numbers stay put
data += parse("batches/wetmarket.txt")   # "Wet Market" conversation (from a Hong Kong street video)
data += parse("batches/sayingyes.txt")   # "Saying Yes" (verb + 了 instead of 是的, from a Mandarin teacher's reel)
data += parse("batches/charpictures.txt")   # "Character Pictures" (口 吃 品 / 日 旦 明 / 目 手 看, from a Mandarin teacher's reel)
data += parse("batches/marketrun.txt")   # "Market Run" (Tai Po Market: butcher + fruit stall, from a learner's reel)
data += parse("batches/yuenlong.txt")   # "Day in Yuen Long" (word-by-word vlog reel)
data += parse("batches/dadscall.txt")   # "Taking Dad's Call" (cartoon reel)
data += parse("batches/soupsugar.txt")   # "Soup or Sugar" (tones reel)
data += parse("batches/welcome.txt")   # "You're Welcome" (answering thanks reel)
data += parse("batches/tenses.txt")   # "Tense Formulas" (grammar reel)
data += parse("batches/bathroom.txt")   # "Bathroom Break" (急屎 reel)
data += parse("batches/noway.txt")   # "No Way!" (有冇搞錯 reel)
data += parse("batches/songs.txt")   # "Songs" (今生缘 cover reel)
data += parse("batches/cat.txt")   # "Cat Cuddles" (我抱猫 reel)
data += parse("batches/tonepair22.txt")   # "Tone Pair 2-2" (tone practice reel)
data += parse("batches/findway.txt")   # "Finding the Way" (问路 reel)
data += parse("batches/notpairs.txt")   # "Yes or Not" (不 pairs reel)
data += parse("batches/whodid.txt")   # "Who Did This?" (golden retriever reel)
data += parse("batches/pronouns.txt")   # "Pronouns" (Portuguese-in-Cantonese reel)
data += parse("batches/tcmdoctor.txt")   # "Chinese Medicine Doctor" (睇中醫 reel)
data += parse("batches/process.txt")   # "Trust the Process" (listening pep-talk reel)
data += parse("batches/bigboss.txt")   # "Big Boss" (老細 bubble tea reel)
data += parse("batches/hotpot.txt")   # "Hot Pot" (slow Chinese vlog reel)
data += parse("batches/countryside.txt")   # "Countryside Trip" (郊野 tone reel)
data += parse("batches/coincidence.txt")   # "What a Coincidence!" (好巧啊 reel)
data += parse("batches/notime.txt")   # "No Time!" (唔夠時間 reel)
data += parse("batches/hkslang.txt")   # "Hong Kong Slang" (slang quiz reel)
data += parse("batches/loseweight.txt")   # "Losing Weight" (減肥 kid reel)
data += parse("batches/softrice.txt")   # "Soft Rice" (食完飯 vs 食軟飯 tone reel)
data += parse("batches/darkhouse.txt")   # "Dark House" (Mandarin gamer-teacher reel)
data += parse("batches/coldsoup.txt")    # "Soup for a Cold" (煲湯 reel)
data += parse("batches/ironing.txt")     # "Ironing or Soup?" (熨/痛/湯 tone reel)
data += parse("batches/noodlelunch.txt") # "Noodle Lunch" (seaweed reel)
data += parse("batches/thisorthat.txt") # "This or That?" (还是 reel)
data += parse("batches/canwords.txt") # "Three Ways to Say Can" (会/能/可以 reel)
data += parse("batches/routine.txt") # "Daily Routine" (sing-along reel)
data += parse("batches/pressure.txt") # "Pressure Cooker" (壓力煲 reel)
data += parse("batches/hungrydad.txt") # "Teaching Dad Cantonese" (肚餓 reel)
data += parse("batches/mealprep.txt") # "Meal Prep" (learner meal-prep reel)
data += parse("batches/pricey.txt") # "Pricey Tea" (Bearded Cowboy teapot reel)
data += parse("batches/shades.txt") # "Light and Dark" (colors reel)
data += parse("batches/beijing.txt") # "Old Beijing" (Bro is fluent in Beijing reel)
data += parse("batches/almost.txt") # "Almost There" (我快…了 reel)
data += parse("batches/accidental.txt") # "Accidental Call" (cantoneseafterhours reel)
data += parse("batches/teatap.txt") # "Tea Tapping" (finger-tap thank-you reel)
data += parse("batches/littlelearner.txt") # "Little Learner" (mom teaching son Cantonese reel)
data += parse("batches/beijingsnow.txt") # "Snow in Beijing" (Tsinghua snow singing reel)
data += parse("batches/taiwanbreakfast.txt") # "Taiwan Breakfast" (笨蛋 prank reel)
data += parse("batches/tacotruck.txt") # "Taco Truck" (trilingual toddler reel)
data += parse("batches/headhair.txt") # "Head or Hair?" (barber slip reel)
data += parse("batches/skewers.txt") # "Night Market Skewers"
data += parse("batches/guangzhou.txt") # "Cantonese in Guangzhou" (street interviews)
data += parse("batches/sushi.txt") # "Sushi Night"
data += parse("batches/catvillage.txt") # "Cat Village"
data += parse("batches/comingthrough.txt") # "Coming Through"
data += parse("batches/banhmi.txt") # "Banh Mi Stand"
data += parse("batches/taiwanthanks.txt") # "Thanks in Taiwanese"
data += parse("batches/gansu.txt") # "Bike Ride in Gansu"
data += parse("batches/protein.txt") # "Protein Powder"
data += parse("batches/guessus.txt") # "Guess Where We're From"
data += parse("batches/jackfruit.txt") # "Jackfruit Auntie"
data += parse("batches/xinjiang.txt") # "I'm Chinese, You Know"
data += parse("batches/tagalog1.txt") # "Tagalog Surprise"
data += parse("batches/courts.txt") # "Sports Courts"
data += parse("batches/porpor.txt") # "Grandma's Dinner"
data += parse("batches/ikea.txt") # "Furniture Store in Spanish"
data += parse("batches/bakit.txt") # "Why Are You Laughing?"
data += parse("batches/zhangye.txt") # "Old Market in Zhangye"
data += parse("batches/rgv.txt") # "Vietnamese Food in Texas"
data += parse("batches/chongqing.txt") # "Chongqing Chili"
data += parse("batches/gifts.txt") # "Thank-You Gifts"
data += parse("batches/birthday.txt") # "Birthday Cake"
data += parse("batches/streetfood.txt") # "Street Food Phrases"
data += parse("batches/recognized.txt") # "Recognized in China"
data += parse("batches/roastduck.txt") # "Roadside Roast Duck"
data += parse("batches/falafel.txt") # "Falafel Stand"
data += parse("batches/gelato.txt") # "Gelato in Shanghai"
data += parse("batches/vnwife.txt") # "Vietnamese Wife?"
data += parse("batches/chaozhou.txt") # "Chaozhou Snacks"
data += parse("batches/bokho.txt") # "Bò Kho Lunch"
data += parse("batches/cashonly.txt") # "Cash Only in Chinatown"
data += parse("batches/heardtoo.txt") # "That's What I've Heard"
data += parse("batches/dentist.txt") # "Trilingual Dentist"
data += parse("batches/fourseven.txt") # "Four or Seven?"
data += parse("batches/dontrun.txt") # "Don't Run Away!"
data += parse("batches/fakelocal.txt") # "Fake Local"
data += parse("batches/online.txt") # "Learned It Online"
data += parse("batches/polite7.txt") # "Polite Cantonese"
data += parse("batches/crossing.txt") # "Crossing the Street"
data += parse("batches/alicante.txt") # "Steak in Alicante"
data += parse("batches/noenglish.txt") # "No English Here"
data += parse("batches/vietshop.txt") # "Vietnamese Shop"
data += parse("batches/peruvian.txt") # "Married a Peruvian"
data += parse("batches/husband.txt") # "Husband Yet?"
data += parse("batches/arabicdeli.txt") # "Arabic at the Deli"
data += parse("batches/smoke.txt") # "Smoky Neighbor"
data += parse("batches/drivethru.txt") # "Drive-Thru in Puerto Rico"
data += parse("batches/arabicsurprise.txt") # "Arabic Surprise"
data += parse("batches/laicai.txt") # "Money, Come!"
data += parse("batches/gamechat.txt") # "Arabic Game Chat"
data += parse("batches/streetsong.txt") # "Street Song"
data += parse("batches/bunbohue.txt") # "Auntie's Noodle Stall"
data += parse("batches/mondaycat.txt") # "Monday Cat"
data += parse("batches/kitchenspanish.txt") # "Two-Language Kitchen"
data += parse("batches/mountainauntie.txt") # "Auntie on the Mountain Road"
data += parse("batches/hospitality.txt") # "Noodle-Shop Kindness"
data += parse("batches/permission.txt") # "Who Said You Could Go Out?"
data += parse("batches/spanishonly.txt") # "Spanish Only!"
data += parse("batches/mamafong.txt") # "Mama Fong's Dialect"
data += parse("batches/icecream.txt") # "Finish the Sentence"
data += parse("batches/notlocal.txt") # ""I'm a Local!""
data += parse("batches/videowords.txt") # "Two Words for Video"
data += parse("batches/kittentree.txt") # "Kitten vs. Christmas Tree"
data += parse("batches/thaitemple.txt") # "Let Me In, I'm Thai!"
data += parse("batches/nevercomeback.txt") # "Never Coming Back!"
data += parse("batches/bendicion.txt") # "Asking for the Blessing"
data += parse("batches/pineapple.txt") # "Pineapple Eyes"
data += parse("batches/catsquirrel.txt") # "Cat vs. Squirrel"
data += parse("batches/xmasmarket.txt") # "Christmas Market"
data += parse("batches/medellin.txt") # "Day in Medellín"
data += parse("batches/singalong.txt") # "Family Sing-Along"
data += parse("batches/cubandom.txt") # "Cuban vs. Dominican"
data += parse("batches/motoprice.txt") # "Motorbike Talk"
data += parse("batches/chinatownauntie.txt") # "Chinatown Auntie"
data += parse("batches/koresore.txt") # "This, That, Which"
data += parse("batches/asktagalog.txt") # "Ask in Tagalog"
data += parse("batches/zhuangmeal.txt") # "A Zhuang Family Meal"
data += parse("batches/huineng.txt") # "Two Ways to Say Can"
data += parse("batches/cambodiasnack.txt") # "Mystery Snack in Cambodia"
data += parse("batches/momvoicenote.txt") # "Mom's Voice Note"
data += parse("batches/starbucksja.txt") # "Japanese at Starbucks"
data += parse("batches/ktvwaitress.txt") # "Karaoke Night"
data += parse("batches/rainnotscary.txt") # "Rain Isn't Scary"
data += parse("batches/songspanish.txt") # "Spanish Through a Song"
data += parse("batches/longface.txt") # "Why the Long Face?"
data += parse("batches/palmsugar.txt") # "Palm Sugar Stand"
data += parse("batches/clippedendings.txt") # "Clipped Endings"
data += parse("batches/boughtahouse.txt") # "We Bought a House"
data += parse("batches/cliffchat.txt") # "Cliff Walk Chat"
data += parse("batches/paellaorder.txt") # "Ordering Paella"
data += parse("batches/vncountries.txt") # "Countries in Vietnamese"
data += parse("batches/buyfuel.txt") # "Buying Fuel"
data += parse("batches/sundaynight.txt") # "Sunday Night"
data += parse("batches/boatlunch.txt") # "Boat Lunch"
data += parse("batches/smoothie.txt") # "Ordering a Smoothie"
data += parse("batches/cantobeginner.txt") # "Cantonese Beginner"
data += parse("batches/cornershop.txt") # "Corner Shop"
data += parse("batches/loanwords.txt") # "Food Loanwords"
data += parse("batches/hkcat.txt") # "Hong Kong with My Cat"
data += parse("batches/cambomarket.txt") # "Cambodian Market"
data += parse("batches/frogstage.txt") # "Frog Sings on Stage"
data += parse("batches/riceplates.txt") # "Rice Plate Feast"
data += parse("batches/eggpuff.txt") # "Fresh Egg Waffle"
data += parse("batches/choclo.txt") # "Choclo in Cusco"
data += parse("batches/waamui.txt") # "Dried Plums in Chinatown"
data += parse("batches/egykitchen.txt") # "Egyptian Kitchen"
data += parse("batches/kinmen.txt") # "Buddha Hand in Kinmen"
data += parse("batches/thaima.txt") # "Dog, Horse, Come"
data += parse("batches/zhongwen.txt") # "My Chinese Is Not Good"
data += parse("batches/jinglebells.txt") # "Cantonese Jingle Bells"
data += parse("batches/office.txt") # "Chinese Office Replies"
data += parse("batches/luolei.txt") # "Why Are You Crying?"
data += parse("batches/dinnerforone.txt") # "Dinner for One"
data += parse("batches/meow.txt") # "Learn to Meow"
data += parse("batches/plum.txt") # "A Spray of Plum Blossoms"
data += parse("batches/superidol.txt") # "Super Idol"
data += parse("batches/midu.txt") # "Midu Mountain Song"
data += parse("batches/daretolove.txt") # "Dare to Love"
data += parse("batches/icansong.txt") # "I Can Jump"
data += parse("batches/speakarabic.txt") # "Do You Speak Arabic?"
data += parse("batches/fivethousand.txt") # "Five Thousand Years"
data += parse("batches/pancake.txt") # "Hand-Grabbed Pancake"
data += parse("batches/osea.txt") # "Sound Like a Spanish Speaker"
data += parse("batches/xingtwister.txt") # "The Xíng Tongue Twister"
data += parse("batches/congqian.txt") # "Back Then You Said"
data += parse("batches/teloregalo.txt") # "I'm Giving It to You"
data += parse("batches/esehombre.txt") # "Take Him Far Away"
data += parse("batches/toisanguess.txt") # "Guess the Toisan Word"
data += parse("batches/taiwanpractice.txt") # "Practice Chinese in Taiwan"
data += parse("batches/spicelevels.txt") # "Spice Levels"
data += parse("batches/firstsnow.txt") # "First Snow"
data += parse("batches/robbedteacher.txt") # "Robbed by a Chinese Teacher"
data += parse("batches/checkout.txt") # "Grocery Checkout"
data += parse("batches/ktvreunion.txt") # "Karaoke After the Reunion"
data += parse("batches/sorry2.txt") # "Two Ways to Say Sorry"
data += parse("batches/cashier3.txt") # "The Trilingual Cashier"
data += parse("batches/canitouch.txt") # "Can I Touch It?"
data += parse("batches/teachermouse.txt") # "Teacher or Mouse?"
data += parse("batches/hurryup.txt") # "Hurry Up!"
data += parse("batches/jordanchef.txt") # "Jordanian Chef in Houston"
data += parse("batches/twoands.txt") # "Two Kinds of And"
data += parse("batches/bamppang.txt") # "Chestnut Bread Tongue Twister"
data += parse("batches/greetreply.txt") # "Greet and Reply"
data += parse("batches/catcall.txt") # "What to Call a Cat"
data += parse("batches/zungfuk.txt") # "Bad Coffee Trap"
data += parse("batches/wear.txt") # "Two Ways to Wear"
data += parse("batches/actionverbs.txt") # "Action Verbs"
data += parse("batches/checkpoint.txt") # "Brazil Checkpoint"
data += parse("batches/kyotolunch.txt") # "Lunch in Kyoto"
data += parse("batches/thaifruit.txt") # "Thai Fruit Stand"
data += parse("batches/sixcups.txt") # "Six Cups of Tea"
data += parse("batches/matchaorder.txt") # "Matcha in Chongqing"
data += parse("batches/novena.txt") # "Christmas Novena"
data += parse("batches/slang4.txt") # "Cantonese Slang in English"
data += parse("batches/craftclass.txt") # "Cold Day Craft Class"
data += parse("batches/xmasapple.txt") # "Christmas Eve Apples"
data += parse("batches/banh.txt") # "Beyond Bánh Mì"
data += parse("batches/cairochat.txt") # "Chinese Meets Arabic"
data += parse("batches/quereact.txt") # "React Like a Spaniard"
data += parse("batches/thereforyou.txt") # "I'm There for You"
data += parse("batches/dethuong.txt") # "So Cute in Vietnamese"
data += parse("batches/darcyes.txt") # "Spanish Tourists in China"
data += parse("batches/gatocitos.txt") # "Christmas Kitties Song"
data += parse("batches/thsr.txt") # "Taiwan Train Announcement"
data += parse("batches/eatvinegar.txt") # "Eat Vinegar"
data += parse("batches/kitchenverbs.txt") # "Kitchen Verbs"
data += parse("batches/fluentsays.txt") # "Beginner vs. Fluent"
data += parse("batches/dirtyplate.txt") # "How Dirty Is It?"
data += parse("batches/electric.txt") # "Electric Words"
data += parse("batches/thursdayspecial.txt") # "Thursday Special"
data += parse("batches/ricewords.txt") # "Rice Words"
data += parse("batches/tennis.txt") # "Tennis in Cantonese"
data += parse("batches/pharmacy.txt") # "Pharmacy in Vietnam"
data += parse("batches/greatwallguide.txt") # "Great Wall Guide"
data += parse("batches/peruride.txt") # "A Ride in Peru"
data += parse("batches/vnaccents.txt") # "Vietnamese Accents"
data += parse("batches/dragonsback.txt") # "Hiking Dragon's Back"
data += parse("batches/missyou.txt") # "Baby, I Miss You"
data += parse("batches/anwords.txt") # "One Word: Ăn"
data += parse("batches/fruitvn.txt") # "Fruit in Vietnam"
data += parse("batches/comeon.txt") # "Come On or Cảm Ơn?"
data += parse("batches/pinpon.txt") # "Pin Pon"
data += parse("batches/sillymelon.txt") # "Melons and Friends"
data += parse("batches/phonecalc.txt") # "The Phone Number Trick"
data += parse("batches/lifemuseum.txt") # "The Museum of Your Life"
data += parse("batches/thaigame.txt") # "A Thai Party Game"
data += parse("batches/redflagcall.txt") # "The Red Flag Phone Call"
data += parse("batches/wantmore.txt") # "I Want More!"
data += parse("batches/ustedjoke.txt") # "Too Polite: Usted"
data += parse("batches/spanishrules.txt") # "Who Invented Spanish?"
data += parse("batches/tigersoap.txt") # "The Tiger and the Soap"
data += parse("batches/cantomando.txt") # "Cantonese to Mandarin"
data += parse("batches/halforange.txt") # "My Half Orange"
data += parse("batches/personala.txt") # "The Personal A"
data += parse("batches/jumparound.txt") # "Jump Around in Chinese", last topic

order = ["Start Here", "Talking About the Day", "Quick Patterns", "Greetings", "Getting to know you", "Family", "Visiting", "Meals", "Small Talk", "Plans", "Around the House", "Cooking Together", "Family Events", "Road Trip", "Travel", "Weather", "Work", "School", "Hobbies", "Swimming", "Running & Biking", "Shopping", "Pets", "Health", "Helping Out", "Learning", "Holidays", "Feelings", "Joking Around", "Goodbyes", "Word Fun", "Food Words", "Mom Talk", "Eating Out", "Colors", "Herbal Shop", "Wet Market", "Saying Yes", "Character Pictures", "Market Run", "Day in Yuen Long", "Taking Dad's Call", "Soup or Sugar", "You're Welcome", "Tense Formulas", "Bathroom Break", "No Way!", "Songs", "Cat Cuddles", "Tone Pair 2-2", "Finding the Way", "Yes or Not", "Who Did This?", "Pronouns", "Chinese Medicine Doctor", "Trust the Process", "Big Boss", "Hot Pot", "Countryside Trip", "What a Coincidence!", "No Time!", "Hong Kong Slang", "Losing Weight", "Soft Rice", "Dark House", "Soup for a Cold", "Ironing or Soup?", "Noodle Lunch", "This or That?", "Three Ways to Say Can", "Daily Routine", "Pressure Cooker", "Teaching Dad Cantonese", "Meal Prep", "Pricey Tea", "Light and Dark", "Old Beijing", "Almost There", "Accidental Call", "Tea Tapping", "Little Learner", "Snow in Beijing", "Taiwan Breakfast", "Taco Truck", "Head or Hair?", "Night Market Skewers", "Cantonese in Guangzhou", "Sushi Night", "Cat Village", "Coming Through", "Banh Mi Stand", "Thanks in Taiwanese", "Bike Ride in Gansu", "Protein Powder", "Guess Where We're From", "Jackfruit Auntie", "I'm Chinese, You Know", "Tagalog Surprise", "Sports Courts", "Grandma's Dinner", "Furniture Store in Spanish", "Why Are You Laughing?", "Old Market in Zhangye", "Vietnamese Food in Texas", "Chongqing Chili", "Thank-You Gifts", "Birthday Cake", "Street Food Phrases", "Recognized in China", "Roadside Roast Duck", "Falafel Stand", "Gelato in Shanghai", "Vietnamese Wife?", "Chaozhou Snacks", "B\u00f2 Kho Lunch", "Cash Only in Chinatown", "That's What I've Heard", "Trilingual Dentist", "Four or Seven?", "Don't Run Away!", "Fake Local", "Learned It Online", "Polite Cantonese", "Crossing the Street", "Steak in Alicante", "No English Here", "Vietnamese Shop", "Married a Peruvian", "Husband Yet?", "Arabic at the Deli", "Smoky Neighbor", "Drive-Thru in Puerto Rico", "Arabic Surprise", "Money, Come!", "Arabic Game Chat", "Street Song", "Auntie's Noodle Stall", "Monday Cat", "Two-Language Kitchen", "Auntie on the Mountain Road", "Noodle-Shop Kindness", "Who Said You Could Go Out?", "Spanish Only!", "Mama Fong's Dialect", "Finish the Sentence", "\"I'm a Local!\"", "Two Words for Video", "Kitten vs. Christmas Tree", "Let Me In, I'm Thai!", "Never Coming Back!", "Asking for the Blessing", "Pineapple Eyes", "Cat vs. Squirrel", "Christmas Market", "Day in Medell\u00edn", "Family Sing-Along", "Cuban vs. Dominican", "Motorbike Talk", "Chinatown Auntie", "This, That, Which", "Ask in Tagalog", "A Zhuang Family Meal", "Two Ways to Say Can", "Mystery Snack in Cambodia", "Mom's Voice Note", "Japanese at Starbucks", "Karaoke Night", "Rain Isn't Scary", "Spanish Through a Song", "Why the Long Face?", "Palm Sugar Stand", "Clipped Endings", "We Bought a House", "Cliff Walk Chat", "Ordering Paella", "Countries in Vietnamese", "Buying Fuel", "Sunday Night", "Boat Lunch", "Ordering a Smoothie", "Cantonese Beginner", "Corner Shop", "Food Loanwords", "Hong Kong with My Cat", "Cambodian Market", "Frog Sings on Stage", "Rice Plate Feast", "Fresh Egg Waffle", "Choclo in Cusco", "Dried Plums in Chinatown", "Egyptian Kitchen", "Buddha Hand in Kinmen", "Dog, Horse, Come", "My Chinese Is Not Good", "Cantonese Jingle Bells", "Chinese Office Replies", "Why Are You Crying?", "Dinner for One", "Learn to Meow", "A Spray of Plum Blossoms", "Super Idol", "Midu Mountain Song", "Dare to Love", "I Can Jump", "Do You Speak Arabic?", "Five Thousand Years", "Hand-Grabbed Pancake", "Sound Like a Spanish Speaker", "The X\u00edng Tongue Twister", "Back Then You Said", "I'm Giving It to You", "Take Him Far Away", "Guess the Toisan Word", "Practice Chinese in Taiwan", "Spice Levels", "First Snow", "Robbed by a Chinese Teacher", "Grocery Checkout", "Karaoke After the Reunion", "Two Ways to Say Sorry", "The Trilingual Cashier", "Can I Touch It?", "Teacher or Mouse?", "Hurry Up!", "Jordanian Chef in Houston", "Two Kinds of And", "Chestnut Bread Tongue Twister", "Greet and Reply", "What to Call a Cat", "Bad Coffee Trap", "Two Ways to Wear", "Action Verbs", "Brazil Checkpoint", "Lunch in Kyoto", "Thai Fruit Stand", "Six Cups of Tea", "Matcha in Chongqing", "Christmas Novena", "Cantonese Slang in English", "Cold Day Craft Class", "Christmas Eve Apples", "Beyond B\u00e1nh M\u00ec", "Chinese Meets Arabic", "React Like a Spaniard", "I'm There for You", "So Cute in Vietnamese", "Spanish Tourists in China", "Christmas Kitties Song", "Taiwan Train Announcement", "Eat Vinegar", "Kitchen Verbs", "Beginner vs. Fluent", "How Dirty Is It?", "Electric Words", "Thursday Special", "Rice Words", "Tennis in Cantonese", "Pharmacy in Vietnam", "Great Wall Guide", "A Ride in Peru", "Vietnamese Accents", "Hiking Dragon's Back", "Baby, I Miss You", "One Word: \u0102n", "Fruit in Vietnam", "Come On or C\u1ea3m \u01a0n?", "Pin Pon", "Melons and Friends", "The Phone Number Trick", "The Museum of Your Life", "A Thai Party Game", "The Red Flag Phone Call", "I Want More!", "Too Polite: Usted", "Who Invented Spanish?", "The Tiger and the Soap", "Cantonese to Mandarin", "My Half Orange", "The Personal A", "Jump Around in Chinese"]
data.sort(key = lambda p: order.index(p["cat"]))

for p in data:
    n = len(p["gloss"])
    for lang in ("yue", "cmn", "tsn", "es", "fr", "de"):
        assert p.get(lang), (p["en"], lang)
        for tok in p[lang]:
            assert all(0 <= r < n for r in tok["refs"]), (p["en"], lang, tok)

import glob, re as _re

def me_tokens(line):
    out = []
    for part in line.split(" ; "):
        w, refs = part.rsplit("/", 1)
        m = _re.match(r"^(.*?)\{(.*)\}$", w.strip())
        hz, rom = (m.group(1).strip(), m.group(2).strip()) if m else (w.strip(), "")
        refs = refs.strip()
        out.append({"hz": hz, "rom": rom, "refs": [] if refs == "-" else [int(r) for r in refs.split(",")]})
    return out

ME_TOK = {"fa": "fa", "la": "apc", "he": "he", "tr": "tr", "pt": "pt", "vi": "vi", "ja": "ja", "tl": "tl", "it": "it"}
ME_FULL = {"fw": "fa_w", "eg": "arz", "ms": "ar"}
by_en = {p["en"]: p for p in data}
miss = []
for f in sorted(glob.glob("me/*.txt")):
    cur = None
    for line in open(f, encoding = "utf-8"):
        line = line.rstrip("\n")
        if line.startswith("= "):
            k, _, en = line[2:].partition(" ")
            cur = data[int(k)] if k.isdigit() and int(k) < len(data) and data[int(k)]["en"] == en.strip() else None
            if cur is None: miss.append(line[2:])
        elif cur is not None and line[:4].rstrip(": ") in ME_TOK and line[2:4] == ": ":
            toks = me_tokens(line[4:])
            n = len(cur["gloss"])
            toks = [dict(t, refs = [r for r in t["refs"] if 0 <= r < n]) for t in toks]
            cur[ME_TOK[line[:2]]] = toks
        elif cur is not None and line[:2] in ME_FULL and line[2:4] == ": ":
            t, _, r = line[4:].partition(" || ")
            cur[ME_FULL[line[:2]]] = {"t": t.strip(), "r": r.strip()}
if miss: print("me: unmatched", len(miss), miss[:3])
print("me coverage:", {k: sum(1 for p in data if p.get(k)) for k in ["pt", "fa", "fa_w", "apc", "arz", "ar", "he", "tr", "vi", "ja", "tl", "it"]})

# Google Translate's version of each sentence (gathered daily by google_ref.py), shown "for comparison".
# Older Cantonese/Mandarin lines from the google*.txt files are kept where they exist.
google_ref = json.load(open("google_ref.json", encoding = "utf-8")) if os.path.exists("google_ref.json") else {}
for p in data:
    for lang, by_en in google_ref.items():
        if p["en"] in by_en and not p.get("g_" + lang):
            p["g_" + lang] = by_en[p["en"]]
print("google lines:", {lang: sum(1 for p in data if p.get("g_" + lang)) for lang in google_ref})

from romanize import annotate, sentence_rom

for p in data:
    p["tip"] = annotate(p.get("tip", ""), p, "yue")
    p["tsn_tip"] = annotate(p.get("tsn_tip", ""), p, "tsn")
    if p.get("g_yue"):
        p["g_yue_rom"] = sentence_rom(p["g_yue"], "yue")
    if p.get("g_cmn"):
        p["g_cmn_rom"] = sentence_rom(p["g_cmn"], "cmn")

page = open("page.html", encoding = "utf-8").read()

from romanize import tag_standalone
g0 = page.index("  const GRAMMAR = {")
g1 = page.index("  const MEASURES = new Set")
page = page[:g0] + tag_standalone(page[g0:g1]) + page[g1:]
page = page.replace("__PHRASES__", json.dumps(data, ensure_ascii = False))
lex = json.load(open("words.json", encoding = "utf-8"))
for f in ("eu/core_eu.txt", "eu/topic_eu.txt"):
    for line in open(f, encoding = "utf-8"):
        en, es, fr, de = line.rstrip("\n").split("|")
        e = lex.setdefault(en.lower(), {})
        e.setdefault("s", es); e.setdefault("f", fr); e.setdefault("d", de)
# Taishanese for everyday words the word list lacks (sources noted in the file); "!" lines fix a wrong entry.
for line in open("tsn_word_fill.txt", encoding = "utf-8"):
    if line.startswith("#") or not line.strip():
        continue
    en, hz, rom, _source = line.rstrip("\n").split("|")
    replace = en.startswith("!")
    en = en.lstrip("!")
    if en in lex and (replace or not lex[en].get("t")):
        lex[en]["t"] = [hz, rom]
# The word list goes after the app's script, as data the app reads when first needed (see lex_data in page.html).
words_json = json.dumps(lex, ensure_ascii = False, separators = (",", ":")).replace("</", "<\\/")
page = page.rstrip("\n") + '\n<script type="application/json" id="polylang-words">' + words_json + '</script>\n'
# One meaning per character, for the "Where the words come from" panel (also covers phrases made up on the fly from the word list).
from etym import build_table
chars = build_table("../dl/cc-cedict/cedict_1_0_ts_utf-8_mdbg.txt", json.dumps(data, ensure_ascii = False) + words_json)
chars_json = json.dumps(chars, ensure_ascii = False, separators = (",", ":")).replace("</", "<\\/")
app_at = page.index("\n<script>\n")                 # before the app's main script, so a card opened from a link has it
page = page[:app_at] + '\n<script type="application/json" id="polylang-chars">' + chars_json + '</script>' + page[app_at:]



open(sys.argv[1], "w", encoding = "utf-8").write(page)

print("phrases:", len(data), "bytes:", len(page.encode()))

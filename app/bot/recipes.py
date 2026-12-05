"""Real Habesha recipes for the disguised front screen, in English, Amharic and Afaan Oromo.

These are ordinary home recipes so the screen looks normal on a shared phone. Amharic and
Oromo wording must be reviewed by native speakers before the demo.
"""

from app.bot.i18n import t

RECIPES = [
    {
        "en": {
            "name": "Shiro Wat (chickpea stew)",
            "ingredients": [
                "1 cup shiro powder",
                "1 large red onion, finely chopped",
                "3 cloves garlic, crushed",
                "2 tbsp niter kibbeh (spiced butter) or oil",
                "1 tomato, chopped (optional)",
                "3 cups hot water",
                "Salt to taste",
                "1–2 green chillies",
            ],
            "steps": [
                "Cook the onion in a dry pot over medium heat for about 5 minutes until soft.",
                "Add the butter or oil, garlic and tomato; cook for 3 minutes.",
                "Pour in the hot water and bring it to a simmer.",
                "Add the shiro powder little by little, stirring all the time so no lumps form.",
                "Simmer for 10–15 minutes, stirring, until thick and smooth. Add water if it "
                "gets too thick.",
                "Add salt and the chillies. Serve hot with injera.",
            ],
        },
        "am": {
            "name": "ሽሮ ወጥ",
            "ingredients": [
                "1 ስኒ ሽሮ ዱቄት",
                "1 ትልቅ ቀይ ሽንኩርት፣ በደቃቁ የተከተፈ",
                "3 ፍሬ ነጭ ሽንኩርት፣ የተደቀቀ",
                "2 የሾርባ ማንኪያ ንጥር ቅቤ ወይም ዘይት",
                "1 ቲማቲም፣ የተከተፈ (አማራጭ)",
                "3 ስኒ የፈላ ውሃ",
                "ጨው በልክ",
                "1–2 ቃሪያ",
            ],
            "steps": [
                "ሽንኩርቱን ያለ ዘይት በመካከለኛ እሳት ለ5 ደቂቃ ያህል አቁላዪ።",
                "ቅቤውን ወይም ዘይቱን፣ ነጭ ሽንኩርቱን እና ቲማቲሙን ጨምረሽ ለ3 ደቂቃ አብስዪ።",
                "የፈላውን ውሃ ጨምረሽ አፍልዪ።",
                "ሽሮውን ጥቂት በጥቂት እየጨመርሽ ሳታቋርጪ አማስዪ።",
                "እስኪወፍር ድረስ ከ10–15 ደቂቃ እያማሰልሽ አብስዪ። በጣም ከወፈረ ውሃ ጨምሪ።",
                "ጨው እና ቃሪያ ጨምረሽ በትኩሱ ከእንጀራ ጋር አቅርቢ።",
            ],
        },
        "om": {
            "name": "Ittoo Shiroo",
            "ingredients": [
                "Daakuu shiroo kuubaayii 1",
                "Qullubbii diimaa guddaa 1, xixiqqeessee kan muramee",
                "Qullubbii adii firii 3, kan tumame",
                "Dhadhaa qulqulluu ykn zayitii fal'aana guddaa 2",
                "Timaatimii 1, kan muramee (filannoo)",
                "Bishaan danfaa kuubaayii 3",
                "Soogidda akka barbaaddetti",
                "Barbaree magariisaa 1–2",
            ],
            "steps": [
                "Qullubbii zayitii malee ibidda giddu-galeessaa irratti daqiiqaa 5 akka "
                "laafutti bilcheessi.",
                "Dhadhaa ykn zayitii, qullubbii adii fi timaatimii dabaliitii daqiiqaa 3 "
                "bilcheessi.",
                "Bishaan danfaa dabaliitii danfisi.",
                "Daakuu shiroo xiqqoo xiqqoon dabalaa osoo hin dhaabin sossobi.",
                "Hanga furdatutti daqiiqaa 10–15 sossobaa bilcheessi. Yoo baay'ee furdate "
                "bishaan dabali.",
                "Soogidda fi barbaree magariisaa dabaliitii buddeena waliin ho'aa dhiyeessi.",
            ],
        },
    },
    {
        "en": {
            "name": "Misir Wat (red lentil stew)",
            "ingredients": [
                "1 cup red lentils, washed",
                "2 red onions, finely chopped",
                "3 tbsp oil",
                "2 tbsp berbere",
                "3 cloves garlic, crushed",
                "1 tsp grated ginger",
                "3 cups water",
                "Salt to taste",
            ],
            "steps": [
                "Cook the onions in a dry pot for 5–8 minutes until soft.",
                "Add the oil and berbere; stir for 2–3 minutes.",
                "Add the garlic and ginger; cook for 2 minutes.",
                "Add the lentils and water. Simmer for 20–25 minutes, stirring, until soft.",
                "Add salt and serve with injera.",
            ],
        },
        "am": {
            "name": "ምስር ወጥ",
            "ingredients": [
                "1 ስኒ ቀይ ምስር፣ የታጠበ",
                "2 ቀይ ሽንኩርት፣ በደቃቁ የተከተፈ",
                "3 የሾርባ ማንኪያ ዘይት",
                "2 የሾርባ ማንኪያ በርበሬ",
                "3 ፍሬ ነጭ ሽንኩርት፣ የተደቀቀ",
                "1 የሻይ ማንኪያ ዝንጅብል፣ የተፈጨ",
                "3 ስኒ ውሃ",
                "ጨው በልክ",
            ],
            "steps": [
                "ሽንኩርቱን ያለ ዘይት ከ5–8 ደቂቃ አቁላዪ።",
                "ዘይቱን እና በርበሬውን ጨምረሽ ለ2–3 ደቂቃ አማስዪ።",
                "ነጭ ሽንኩርቱን እና ዝንጅብሉን ጨምረሽ ለ2 ደቂቃ አብስዪ።",
                "ምስሩን እና ውሃውን ጨምረሽ እስኪበስል ድረስ ከ20–25 ደቂቃ እያማሰልሽ አብስዪ።",
                "ጨው ጨምረሽ ከእንጀራ ጋር አቅርቢ።",
            ],
        },
        "om": {
            "name": "Ittoo Misira",
            "ingredients": [
                "Misira diimaa kuubaayii 1, kan dhiqame",
                "Qullubbii diimaa 2, xixiqqeessee kan muramee",
                "Zayitii fal'aana guddaa 3",
                "Barbaree fal'aana guddaa 2",
                "Qullubbii adii firii 3, kan tumame",
                "Zinjibila fal'aana xiqqaa 1, kan caccabsame",
                "Bishaan kuubaayii 3",
                "Soogidda akka barbaaddetti",
            ],
            "steps": [
                "Qullubbii zayitii malee daqiiqaa 5–8 akka laafutti bilcheessi.",
                "Zayitii fi barbaree dabaliitii daqiiqaa 2–3 sossobi.",
                "Qullubbii adii fi zinjibila dabaliitii daqiiqaa 2 bilcheessi.",
                "Misira fi bishaan dabaliitii hanga bilchaatutti daqiiqaa 20–25 sossobaa "
                "bilcheessi.",
                "Soogidda dabaliitii buddeena waliin dhiyeessi.",
            ],
        },
    },
    {
        "en": {
            "name": "Doro Wat (chicken stew)",
            "ingredients": [
                "1 chicken, skinned and cut into 12 pieces",
                "1 lemon",
                "4 large red onions, finely chopped",
                "½ cup niter kibbeh (spiced butter)",
                "3–4 tbsp berbere",
                "4 cloves garlic and 1 tbsp ginger, crushed",
                "6 eggs, boiled and peeled",
                "1 tsp korerima",
                "Salt and water as needed",
            ],
            "steps": [
                "Wash the chicken in water with lemon juice and salt, then rinse.",
                "Cook the onions slowly in a dry pot for 20–30 minutes, stirring, until deep "
                "brown. Add a little water if they stick.",
                "Add the butter and berbere; cook for 10 minutes.",
                "Add the garlic and ginger; cook for 5 minutes.",
                "Add the chicken and 1–2 cups of water. Simmer for 35–45 minutes until tender.",
                "Cut small slits in the eggs and add them with the korerima. Simmer for 10 "
                "minutes and adjust the salt.",
                "Serve with injera and ayib (fresh cheese).",
            ],
        },
        "am": {
            "name": "ዶሮ ወጥ",
            "ingredients": [
                "1 ዶሮ፣ ቆዳው ተገፍፎ በ12 ብልት የተበለተ",
                "1 ሎሚ",
                "4 ትልቅ ቀይ ሽንኩርት፣ በደቃቁ የተከተፈ",
                "½ ስኒ ንጥር ቅቤ",
                "3–4 የሾርባ ማንኪያ በርበሬ",
                "4 ፍሬ ነጭ ሽንኩርት እና 1 የሾርባ ማንኪያ ዝንጅብል፣ የተደቀቀ",
                "6 የተቀቀለ እና የተላጠ እንቁላል",
                "1 የሻይ ማንኪያ ኮረሪማ",
                "ጨው እና ውሃ በልክ",
            ],
            "steps": [
                "ዶሮውን በሎሚ እና በጨው ውሃ አጥበሽ አለቅልቂው።",
                "ሽንኩርቱን ያለ ዘይት በዝግታ እሳት ከ20–30 ደቂቃ እያማሰልሽ እስኪቀላ አቁላዪ፤ ከያዘ ትንሽ ውሃ ጨምሪ።",
                "ቅቤውን እና በርበሬውን ጨምረሽ ለ10 ደቂቃ አብስዪ።",
                "ነጭ ሽንኩርቱን እና ዝንጅብሉን ጨምረሽ ለ5 ደቂቃ አብስዪ።",
                "ዶሮውን እና 1–2 ስኒ ውሃ ጨምረሽ እስኪበስል ከ35–45 ደቂቃ አብስዪ።",
                "እንቁላሎቹን በቢላ በትንሹ ሰንጥቀሽ ከኮረሪማው ጋር ጨምሪ፤ ለ10 ደቂቃ አብስዪ። ጨው አስተካክዪ።",
                "ከእንጀራ እና ከአይብ ጋር አቅርቢ።",
            ],
        },
        "om": {
            "name": "Ittoo Lukkuu",
            "ingredients": [
                "Lukkuu 1, gogaan irraa mulqamee kutaa 12tti kan qoodame",
                "Loomii 1",
                "Qullubbii diimaa guddaa 4, xixiqqeessee kan muramee",
                "Dhadhaa qulqulluu kuubaayii ½",
                "Barbaree fal'aana guddaa 3–4",
                "Qullubbii adii firii 4 fi zinjibila fal'aana guddaa 1, kan tumame",
                "Hanqaaquu 6, kan bilchaatee fi qolli irraa baafame",
                "Korarima fal'aana xiqqaa 1",
                "Soogidda fi bishaan akka barbaachisutti",
            ],
            "steps": [
                "Lukkuu bishaan loomii fi soogidda qabuun dhiqiitii qulqulleessi.",
                "Qullubbii zayitii malee ibidda suutaa irratti daqiiqaa 20–30 sossobaa hanga "
                "diimatutti bilcheessi; yoo qabate bishaan xiqqoo dabali.",
                "Dhadhaa fi barbaree dabaliitii daqiiqaa 10 bilcheessi.",
                "Qullubbii adii fi zinjibila dabaliitii daqiiqaa 5 bilcheessi.",
                "Lukkuu fi bishaan kuubaayii 1–2 dabaliitii hanga laafutti daqiiqaa 35–45 "
                "bilcheessi.",
                "Hanqaaquu xiqqoo qal'isii korarima waliin dabali; daqiiqaa 10 bilcheessi. "
                "Soogidda sirreessi.",
                "Buddeena fi ayibii waliin dhiyeessi.",
            ],
        },
    },
]


def count() -> int:
    return len(RECIPES)


def render(lang: str, index: int) -> str:
    """One recipe as plain text in her language (English if a translation is missing)."""
    entry = RECIPES[index % len(RECIPES)]
    recipe = entry.get(lang) or entry["en"]
    lines = [f"🍲 {recipe['name']}", "", f"{t(lang, 'recipe_ingredients')}:"]
    lines += [f"• {item}" for item in recipe["ingredients"]]
    lines += ["", f"{t(lang, 'recipe_steps')}:"]
    lines += [f"{i}. {step}" for i, step in enumerate(recipe["steps"], 1)]
    return "\n".join(lines)

from flask import Flask, jsonify, request
from flask_cors import CORS
import random
import re

app = Flask(__name__)
CORS(app)

# The Keyword Map for NLP
keywords_map = {
    "sad": ["sad", "depressed", "heartbroken", "crying", "grief", "sorrow", "empty", "lonely", "alone", "hopeless", "hurt", "pain", "tears"],
    "anxious": ["anxious", "worried", "stressed", "panic", "fear", "scared", "overthinking", "nervous", "future", "restless", "exam", "test", "pressure"],
    "angry": ["angry", "mad", "frustrated", "annoyed", "furious", "irritated", "hate", "unfair", "betrayed", "rage"],
    "lost": ["confused", "lost", "unsure", "doubt", "directionless", "stuck", "guide", "path", "purpose", "meaning"],
    "sick": ["sick", "ill", "pain", "unwell", "disease", "health", "hospital", "fever", "hurting"],
    "repentance": ["sin", "mistake", "guilty", "regret", "forgive", "repent", "haram", "bad", "sorry", "flawed", "failed", "weak"],
    "grateful": ["grateful", "thankful", "blessed", "happy", "joy", "alhamdulillah", "good", "success", "won", "achieved", "passed"]
}

# The Fully Authentic Database with Surah and Hadith Names
spiritual_guide = {
    "sad": [
        {"arabic": "وَلَا تَهِنُوا وَلَا تَحْزَنُوا وَأَنتُمُ الْأَعْلَوْنَ إِن كُنتُم مُّؤْمِنِينَ", "translation": "So do not weaken and do not grieve, and you will be superior if you are true believers.", "explanation": "Allah comforts the believers, reminding them that worldly setbacks should not cause deep sorrow.", "ref": "Quran, Surah Aali Imran 3:139", "word": "grieve"},
        {"arabic": "إِنَّمَا أَشْكُو بَثِّي وَحُزْنِي إِلَى اللَّهِ", "translation": "I only complain of my suffering and my grief to Allah.", "explanation": "The words of Prophet Yaqub (AS). It is perfectly okay to be sad, but direct your tears to the Almighty.", "ref": "Quran, Surah Yusuf 12:86", "word": "grief"},
        {"arabic": "فَإِنَّ مَعَ الْعُسْرِ يُسْرًا - إِنَّ مَعَ الْعُسْرِ يُسْرًا", "translation": "For indeed, with hardship will be ease. Indeed, with hardship will be ease.", "explanation": "Allah emphasizes twice that ease doesn't just come *after* hardship, it accompanies it.", "ref": "Quran, Surah Ash-Sharh 94:5-6", "word": "hardship"},
        {"arabic": "اللَّهُمَّ إِنِّي أَعُوذُ بِكَ مِنَ الْهَمِّ وَالْحَزَنِ", "translation": "O Allah, I seek refuge in You from anxiety and sorrow.", "explanation": "A powerful daily dua of the Prophet (ﷺ) to protect the heart from being consumed by sadness.", "ref": "Hadith, Sahih al-Bukhari 2893", "word": "sorrow"},
        {"arabic": "لَّا إِلَٰهَ إِلَّا أَنتَ سُبْحَانَكَ إِنِّي كُنتُ مِنَ الظَّالِمِينَ", "translation": "There is no deity except You; exalted are You. Indeed, I have been of the wrongdoers.", "explanation": "The dua of Yunus (AS) in the belly of the whale. When you are in the darkest depths of sadness, glorify Him.", "ref": "Quran, Surah Al-Anbiya 21:87", "word": "exalted"},
        {"arabic": "يَا أَيُّهَا الَّذِينَ آمَنُوا اسْتَعِينُوا بِالصَّبْرِ وَالصَّلَاةِ ۚ إِنَّ اللَّهَ مَعَ الصَّابِرِينَ", "translation": "O you who have believed, seek help through patience and prayer. Indeed, Allah is with the patient.", "explanation": "You are never truly alone in your sadness; Allah is intimately close to those who are patient.", "ref": "Quran, Surah Al-Baqarah 2:153", "word": "patience"}
    ],
    "anxious": [
        {"arabic": "أَلَا بِذِكْرِ اللَّهِ تَطْمَئِنُّ الْقُلُوبُ", "translation": "Unquestionably, by the remembrance of Allah hearts are assured.", "explanation": "Anxiety happens when we focus on the unknown. Peace comes when we remember the One who controls it all.", "ref": "Quran, Surah Ar-Ra'd 13:28", "word": "assured"},
        {"arabic": "وَمَن يَتَوَكَّلْ عَلَى اللَّهِ فَهُوَ حَسْبُهُ", "translation": "And whoever relies upon Allah - then He is sufficient for him.", "explanation": "If Allah is taking care of your affairs, what is there left to worry about?", "ref": "Quran, Surah At-Talaq 65:3", "word": "sufficient"},
        {"arabic": "لَا يُكَلِّفُ اللَّهُ نَفْسًا إِلَّا وُسْعَهَا", "translation": "Allah does not burden a soul beyond that it can bear.", "explanation": "Whatever you are stressing over, Allah has already equipped you with the exact strength needed to handle it.", "ref": "Quran, Surah Al-Baqarah 2:286", "word": "burden"},
        {"arabic": "لَا تَحْزَنْ إِنَّ اللَّهَ مَعَنَا", "translation": "Do not be sad [or afraid]; indeed, Allah is with us.", "explanation": "The comforting words of the Prophet (ﷺ) to Abu Bakr in the cave when they were surrounded by enemies.", "ref": "Quran, Surah At-Tawbah 9:40", "word": "afraid"},
        {"arabic": "حَسْبُنَا اللَّهُ وَنِعْمَ الْوَكِيلُ", "translation": "Sufficient for us is Allah, and He is the best Disposer of affairs.", "explanation": "When facing an overwhelming situation, surrender the outcome to the Best of Planners.", "ref": "Quran, Surah Aali Imran 3:173", "word": "Disposer"}
    ],
    "angry": [
        {"arabic": "وَالْكَاظِمِينَ الْغَيْظَ وَالْعَافِينَ عَنِ النَّاسِ ۗ وَاللَّهُ يُحِبُّ الْمُحْسِنِينَ", "translation": "Who restrain anger and who pardon the people - and Allah loves the doers of good.", "explanation": "Swallowing your anger and forgiving others is one of the highest forms of emotional intelligence.", "ref": "Quran, Surah Aali Imran 3:134", "word": "anger"},
        {"arabic": "لَيْسَ الشَّدِيدُ بِالصُّرَعَةِ، إِنَّمَا الشَّدِيدُ الَّذِي يَمْلِكُ نَفْسَهُ عِنْدَ الْغَضَبِ", "translation": "The strong is not the one who overcomes the people by his strength, but the strong is the one who controls himself while in anger.", "explanation": "True strength in Islam is emotional regulation, not physical dominance.", "ref": "Hadith, Sahih al-Bukhari 6114", "word": "controls"},
        {"arabic": "إِذَا غَضِبَ أَحَدُكُمْ وَهُوَ قَائِمٌ فَلْيَجْلِسْ فَإِنْ ذَهَبَ عَنْهُ الْغَضَبُ وَإِلاَّ فَلْيَضْطَجِعْ", "translation": "If one of you gets angry while standing, let him sit down; if the anger leaves him, well and good; otherwise let him lie down.", "explanation": "A practical psychological tool from the Prophet (ﷺ) to change your physical state to calm your mental state.", "ref": "Hadith, Sunan Abi Dawud 4782", "word": "angry"},
        {"arabic": "وَإِذَا مَا غَضِبُوا هُمْ يَغْفِرُونَ", "translation": "And when they are angry, they forgive.", "explanation": "A beautiful trait of the believers described by Allah; they do not let anger dictate their actions.", "ref": "Quran, Surah Ash-Shuraa 42:37", "word": "forgive"},
        {"arabic": "أَعُوذُ بِاللَّهِ مِنَ الشَّيْطَانِ الرَّجِيمِ", "translation": "I seek refuge with Allah from the cursed Satan.", "explanation": "The Prophet (ﷺ) said uttering this simple phrase removes the heat of anger.", "ref": "Hadith, Sahih al-Bukhari 3282", "word": "refuge"}
    ],
    "lost": [
        {"arabic": "وَوَجَدَكَ ضَالًّا فَهَدَىٰ", "translation": "And He found you lost and guided you.", "explanation": "When you don't know which path to take, turn to Allah. He is the ultimate Guide.", "ref": "Quran, Surah Ad-Duha 93:7", "word": "guided"},
        {"arabic": "اهْدِنَا الصِّرَاطَ الْمُسْتَقِيمَ", "translation": "Guide us to the straight path.", "explanation": "The most important dua we make multiple times a day. If you feel lost, recite Surah Fatiha with deep reflection.", "ref": "Quran, Surah Al-Fatihah 1:6", "word": "straight"},
        {"arabic": "وَإِذَا سَأَلَكَ عِبَادِي عَنِّي فَإِنِّي قَرِيبٌ ۖ أُجِيبُ دَعْوَةَ الدَّاعِ إِذَا دَعَانِ", "translation": "And when My servants ask you concerning Me - indeed I am near. I respond to the invocation of the supplicant when he calls upon Me.", "explanation": "You are never disconnected. Whenever you feel lost, just call out; He is listening.", "ref": "Quran, Surah Al-Baqarah 2:186", "word": "supplicant"},
        {"arabic": "رَبِّ اشْرَحْ لِي صَدْرِي - وَيَسِّرْ لِي أَمْرِي", "translation": "My Lord, expand for me my breast [with assurance] and ease for me my task.", "explanation": "The dua of Prophet Musa (AS) when faced with a massive, overwhelming task.", "ref": "Quran, Surah Taha 20:25-26", "word": "expand"},
        {"arabic": "عَسَىٰ رَبِّي أَن يَهْدِيَنِي سَوَاءَ السَّبِيلِ", "translation": "Perhaps my Lord will guide me to the sound way.", "explanation": "Even prophets felt unsure of the road ahead. Trust that He will direct your footsteps.", "ref": "Quran, Surah Al-Qasas 28:22", "word": "sound"}
    ],
    "sick": [
        {"arabic": "وَإِذَا مَرِضْتُ فَهُوَ يَشْفِينِ", "translation": "And when I am ill, it is He who cures me.", "explanation": "Recognize that while we take medicine, the actual cure comes solely from Allah.", "ref": "Quran, Surah Ash-Shu'ara 26:80", "word": "cures"},
        {"arabic": "أَذْهِبِ الْبَاسَ رَبَّ النَّاسِ، اشْفِ وَأَنْتَ الشَّافِي", "translation": "O Lord of the people, remove this pain and cure it, You are the one who cures.", "explanation": "A beautiful healing dua of the Prophet (ﷺ).", "ref": "Hadith, Sahih al-Bukhari 5743", "word": "remove"},
        {"arabic": "مَا يُصِيبُ الْمُسْلِمَ مِنْ نَصَبٍ وَلاَ وَصَبٍ... إِلاَّ كَفَّرَ اللَّهُ بِهَا مِنْ خَطَايَاهُ", "translation": "No fatigue, nor disease, nor sorrow, nor sadness, nor hurt, nor distress befalls a Muslim, even if it were the prick he receives from a thorn, but that Allah expiates some of his sins for that.", "explanation": "Your pain is not meaningless. Every second of sickness is washing away your sins.", "ref": "Hadith, Sahih al-Bukhari 5641", "word": "expiates"},
        {"arabic": "أَنِّي مَسَّنِيَ الضُّرُّ وَأَنتَ أَرْحَمُ الرَّاحِمِينَ", "translation": "Indeed, adversity has touched me, and you are the Most Merciful of the merciful.", "explanation": "The dua of Prophet Ayyub (AS) after years of severe illness. A masterclass in making dua with beautiful manners.", "ref": "Quran, Surah Al-Anbiya 21:83", "word": "adversity"},
        {"arabic": "قَدْ جَاءَتْكُم مَّوْعِظَةٌ مِّن رَّبِّكُمْ وَشِفَاءٌ لِّمَا فِي الصُّدُورِ", "translation": "There has come to you instruction from your Lord and healing for what is in the breasts.", "explanation": "The Quran itself is a cure, especially for ailments of the heart, mind, and soul.", "ref": "Quran, Surah Yunus 10:57", "word": "healing"}
    ],
    "repentance": [
        {"arabic": "رَبَّنَا ظَلَمْنَا أَنفُسَنَا وَإِن لَّمْ تَغْفِرْ لَنَا وَتَرْحَمْنَا لَنَكُونَنَّ مِنَ الْخَاسِرِينَ", "translation": "Our Lord, we have wronged ourselves, and if You do not forgive us and have mercy upon us, we will surely be among the losers.", "explanation": "The dua of Adam and Hawa. True repentance starts with taking accountability.", "ref": "Quran, Surah Al-A'raf 7:23", "word": "wronged"},
        {"arabic": "قُلْ يَا عِبَادِيَ الَّذِينَ أَسْرَفُوا عَلَىٰ أَنفُسِهِمْ لَا تَقْنَطُوا مِن رَّحْمَةِ اللَّهِ ۚ إِنَّ اللَّهَ يَغْفِرُ الذُّنُوبَ جَمِيعًا", "translation": "Say, 'O My servants who have transgressed against themselves, do not despair of the mercy of Allah. Indeed, Allah forgives all sins.'", "explanation": "The most hope-giving verse in the Quran. No matter what you did, His mercy is bigger.", "ref": "Quran, Surah Az-Zumar 39:53", "word": "despair"},
        {"arabic": "وَالَّذِينَ إِذَا فَعَلُوا فَاحِشَةً أَوْ ظَلَمُوا أَنفُسَهُمْ ذَكَرُوا اللَّهَ فَاسْتَغْفَرُوا لِذُنُوبِهِمْ", "translation": "And those who, when they commit an immorality or wrong themselves, remember Allah and seek forgiveness for their sins...", "explanation": "Allah does not expect you to be flawless. He just expects you to return to Him when you fall.", "ref": "Quran, Surah Aali Imran 3:135", "word": "immorality"},
        {"arabic": "لَلَّهُ أَشَدُّ فَرَحًا بِتَوْبَةِ عَبْدِهِ حِينَ يَتُوبُ إِلَيْهِ", "translation": "Allah rejoices more over the repentance of His slave when he repents to Him than one of you who finds his lost camel in a desolate land.", "explanation": "Allah is not waiting to punish you; He is excitedly waiting for you to come back to Him.", "ref": "Hadith, Sahih Muslim 2747", "word": "rejoices"},
        {"arabic": "يَا أَيُّهَا الَّذِينَ آمَنُوا تُوبُوا إِلَى اللَّهِ تَوْبَةً نَّصُوحًا", "translation": "O you who have believed, repent to Allah with sincere repentance.", "explanation": "Sincere repentance means you feel regret and have a firm intention not to return to the sin.", "ref": "Quran, Surah At-Tahrim 66:8", "word": "sincere"}
    ],
    "grateful": [
        {"arabic": "وَإِذْ تَأَذَّنَ رَبُّكُمْ لَئِن شَكَرْتُمْ لَأَزِيدَنَّكُمْ", "translation": "If you are grateful, I will surely increase you...", "explanation": "Gratitude is the key to abundance. When you thank Allah for what you have, He promises to give you more.", "ref": "Quran, Surah Ibrahim 14:7", "word": "increase"},
        {"arabic": "الْحَمْدُ لِلَّهِ الَّذِي بِنِعْمَتِهِ تَتِمُّ الصَّالِحَاتُ", "translation": "Praise be to Allah, by Whose grace good deeds are completed.", "explanation": "A beautiful dua the Prophet (ﷺ) used to say when something good happened.", "ref": "Hadith, Sunan Ibn Majah 3803", "word": "grace"},
        {"arabic": "فَبِأَيِّ آلَاءِ رَبِّكُمَا تُكَذِّبَانِ", "translation": "So which of the favors of your Lord would you deny?", "explanation": "A powerful repeating reminder in Surah Ar-Rahman to look around and acknowledge the endless blessings we take for granted.", "ref": "Quran, Surah Ar-Rahman 55:13", "word": "favors"},
        {"arabic": "فَاذْكُرُونِي أَذْكُرْكُمْ وَاشْكُرُوا لِي وَلَا تَكْفُرُونِ", "translation": "So remember Me; I will remember you. And be grateful to Me and do not deny Me.", "explanation": "The ultimate honor: if you remember Allah in gratitude, the Creator of the universe remembers you.", "ref": "Quran, Surah Al-Baqarah 2:152", "word": "remember"},
        {"arabic": "انْظُرُوا إِلَى مَنْ هُوَ أَسْفَلَ مِنْكُمْ وَلاَ تَنْظُرُوا إِلَى مَنْ هُوَ فَوْقَكُمْ", "translation": "Look at those who are beneath you and do not look at those who are above you, for it is more suitable that you should not disparage the blessing of Allah.", "explanation": "The secret to contentment. Stop looking at what others have, and look at those who pray for what you have.", "ref": "Hadith, Sahih Muslim 2963", "word": "disparage"}
    ]
}

@app.route('/analyze_text', methods=['POST'])
def analyze_text():
    data = request.json
    user_text = data.get("text", "").lower()

    if not user_text:
        return jsonify({"status": "error"}), 400

    if user_text in spiritual_guide:
        best_category = user_text
    else:
        scores = {category: 0 for category in keywords_map}
        words = re.findall(r'\b\w+\b', user_text) 

        for word in words:
            for category, keywords in keywords_map.items():
                if word in keywords:
                    scores[category] += 1

        best_category = max(scores, key=scores.get)
        if scores[best_category] == 0:
            best_category = "lost"

    selection = random.choice(spiritual_guide[best_category])
    
    return jsonify({
        "status": "success",
        "arabic": selection["arabic"],
        "translation": selection["translation"],
        "explanation": selection["explanation"],
        "ref": selection["ref"],
        "word_to_hide": selection["word"]
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
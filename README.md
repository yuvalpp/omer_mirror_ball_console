# Orbit 3.1

> **Design review:** The 3.1 print files can be used for fit samples and supported bench prototyping. Overhead installation and loaded motion remain blocked by unresolved load retention, independent secondary attachment and control issues. Review [the findings](docs/Orbit-3.1-Design-Review.pdf) before fabrication.

![Orbit 3.1](media/hero.jpg)

**English:** A motorised mirror ball that lowers from the ceiling, spins, and retracts. Every structural part is 3D printed in PETG or ABS on a 256 mm bed (Bambu Lab P2S), and an ESP32 runs it over Wi-Fi. The documentation is in Hebrew. **The prototype hasn't been built yet:** strength figures are calculations, and the firmware compiles for the ESP32 but has only been tested in simulation. Have someone qualified check the design and the ceiling fixing before anything hangs over people.

<div dir="rtl">

כדור מראות שיורד מהתקרה, מסתובב וחוזר למקומו. כל החלקים המבניים מודפסים ב‑PETG או ABS, והבקר הוא ESP32.

> ⚠️ **אב הטיפוס עוד לא נבנה.** החוזק והמומנט הם חישוב, והקוד נבדק בסימולציה בלבד. לפני שתולים כדור מעל אנשים, מישהו מוסמך צריך לבדוק את התכנון ואת העיגון לתקרה.

## איך זה עובד

![שני המנועים מסובבים את הכדור, ומנוע אחד מוריד אותו](media/mechanism.gif)

שני מנועים קטנים מניעים שני גלגלים על אותו ציר. כשהם באותה מהירות הכדור מסתובב במקום, וכשרק התוף מסתובב הכדור יורד או עולה. [הסרטון המלא](media/orbit-3.1-video.mp4) מציג את כל המנגנון.

| נתון | ערך |
| --- | --- |
| כדור | קוטר 200 מ״מ, כ‑300 גרם |
| מהלך | 202.5 מ״מ |
| גובה מהתקרה, למעלה / למטה | 252 / 454 מ״מ |
| סיבוב | עד 4 סל״ד, לשני הכיוונים |
| הזנה | מטען USB, מתח 5V, לפחות 2A |
| פילמנט | כ‑470 גרם |

## מאיפה מתחילים

1. קרא את [ביקורת התכנון](docs/Orbit-3.1-Design-Review.pdf) ואת [תיק התכנון](docs/design-dossier.md) ([PDF](docs/design-dossier.pdf)).
2. הזמן לפי [רשימת הרכש](hardware/bom/bom.csv), עם קישורים לאליאקספרס ([Excel](hardware/bom/bom.xlsx)).
3. מדוד את הלוח והמנוע. התחל בדגימות התאמה ובהדפסת ניסיון נתמכת לפי [הנחיות ההדפסה](hardware/print).
4. הרכב לפי [השרטוטים](hardware/drawings/orbit-3.1-drawings-a3.pdf) והתיק.
5. צרוב את [התוכנה](firmware), ועשה את כל הבדיקות שבתיק לפני התלייה.

## מה יש כאן

| תיקייה | תוכן |
| --- | --- |
| [docs](docs) | תיק תכנון: הרכבה, חיווט, הפעלה, בדיקות, בטיחות |
| [hardware/bom](hardware/bom) | רשימת רכש ומיקומי ברגים |
| [hardware/print](hardware/print) | קובצי 3MF ו‑STL להדפסה |
| [hardware/drawings](hardware/drawings) | 12 גיליונות A3 |
| [hardware/cad](hardware/cad) | מודל STEP ומקור פרמטרי |
| [firmware](firmware) | קוד ESP32 וסימולטור |
| [examples/NanoESP32_XY017_DMX_Test](examples/NanoESP32_XY017_DMX_Test) | בדיקת הפנס והשליטה העובדת עם Nano ESP32 |
| [media](media) | סרטון ותמונות |
| [tools](tools) | הסקריפטים שמייצרים את השרטוטים והסרטון |
| [archive/orbit-2.0-mechanical](archive/orbit-2.0-mechanical) | התכנון הקודם, לעיון בלבד |

[מה השתנה בין הגרסאות](CHANGELOG.md)

</div>

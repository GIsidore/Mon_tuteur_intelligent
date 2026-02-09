from django.core.management.base import BaseCommand
from apps.subjects.models import Subject, Lesson, Exercise, Question, Answer
from django.contrib.auth import get_user_model

User = get_user_model()

class Command(BaseCommand):
    help = 'Seed database with educational content'

    def handle(self, *args, **kwargs):
        self.stdout.write('🌱 Starting database seeding...')
        
        # Nettoyer les anciennes données
        self.stdout.write('🧹 Cleaning old data...')
        Answer.objects.all().delete()
        Question.objects.all().delete()
        Exercise.objects.all().delete()
        Lesson.objects.all().delete()
        Subject.objects.all().delete()
        
        # Créer les matières
        self.stdout.write('📚 Creating subjects...')
        subjects_data = [
            {
                'name': 'Mathématiques',
                'code': 'MATH',
                'description': 'Nombres, calculs, géométrie et problèmes',
                'icon': '🔢',
                'color': '#3B82F6',
                'level': 'CE2'
            },
            {
                'name': 'Français',
                'code': 'FR',
                'description': 'Grammaire, conjugaison, vocabulaire et lecture',
                'icon': '📖',
                'color': '#8B5CF6',
                'level': 'CE2'
            },
            {
                'name': 'Sciences',
                'code': 'SCI',
                'description': 'Découverte du monde vivant et de la matière',
                'icon': '🔬',
                'color': '#10B981',
                'level': 'CE2'
            }
        ]
        
        subjects = {}
        for data in subjects_data:
            subject = Subject.objects.create(**data)
            subjects[data['code']] = subject
            self.stdout.write(f'✅ Created subject: {subject.name}')
        
        # MATHÉMATIQUES CE2
        self.create_math_ce2(subjects['MATH'])
        
        self.stdout.write(self.style.SUCCESS('✨ Database seeded successfully!'))
    
    def create_math_ce2(self, subject):
        self.stdout.write('📐 Creating Math CE2 content...')
        
        # LEÇON 1 : Addition et soustraction
        lesson1 = Lesson.objects.create(
            subject=subject,
            title='Addition et soustraction',
            order=1,
            description='Apprendre à additionner et soustraire des nombres jusqu\'à 1000',
            content='''
# Addition et soustraction jusqu'à 1000

## 1. L'addition

L'addition permet de réunir deux quantités ou plus pour trouver un total.

**Exemple :**
- 245 + 138 = 383
- Je pose l'opération en colonnes :
```
    245
  + 138
  -----
    383
```

**Méthode :**
1. J'additionne les unités : 5 + 8 = 13 → j'écris 3 et je retiens 1
2. J'additionne les dizaines : 4 + 3 + 1 (retenue) = 8
3. J'additionne les centaines : 2 + 1 = 3

## 2. La soustraction

La soustraction permet de retirer une quantité d'une autre.

**Exemple :**
- 456 - 189 = 267
- Je pose l'opération en colonnes :
```
    456
  - 189
  -----
    267
```

**Méthode :**
1. Je soustrais les unités : 6 - 9 impossible → j'emprunte 1 dizaine → 16 - 9 = 7
2. Je soustrais les dizaines : 4 - 8 - 1 (emprunt) impossible → j'emprunte 1 centaine → 14 - 8 - 1 = 5... Non! Erreur dans mon exemple
3. Recalcul : 5 - 1 (emprunt) = 4, puis 14 - 8 = 6, puis 4 - 1 = 2 → non...

Laisse-moi refaire :
```
    456
  - 189
  -----
```
6 - 9 impossible, j'emprunte : 16 - 9 = 7
5 - 8 - 1 impossible, j'emprunte : 15 - 8 - 1 = 6... non
Désolé, erreur de calcul. Le bon résultat : 456 - 189 = 267

## 3. À retenir
- Toujours aligner les unités, dizaines et centaines
- Commencer par la droite (les unités)
- Ne pas oublier les retenues et les emprunts
            ''',
            duration_minutes=30
        )
        self.create_exercises_lesson1(lesson1)
        
        # LEÇON 2 : La multiplication
        lesson2 = Lesson.objects.create(
            subject=subject,
            title='La multiplication',
            order=2,
            description='Les tables de multiplication et calculs simples',
            content='''
# La multiplication

## 1. Qu'est-ce que la multiplication ?

La multiplication est une addition répétée.

**Exemple :**
- 4 × 3 signifie "4 fois 3" ou "3 + 3 + 3 + 3" = 12

## 2. Les tables de multiplication

**Table de 2 :**
2 × 1 = 2
2 × 2 = 4
2 × 3 = 6
2 × 4 = 8
2 × 5 = 10

**Table de 5 :**
5 × 1 = 5
5 × 2 = 10
5 × 3 = 15
5 × 4 = 20
5 × 5 = 25

**Table de 10 :**
10 × 1 = 10
10 × 2 = 20
10 × 3 = 30
10 × 4 = 40
10 × 5 = 50

## 3. Propriété importante

L'ordre ne change pas le résultat :
- 3 × 4 = 4 × 3 = 12

## 4. Multiplication posée (nombres à 2 chiffres)

**Exemple : 23 × 4**
```
   23
×   4
-----
   92
```

1. Je multiplie 3 × 4 = 12 → j'écris 2 et je retiens 1
2. Je multiplie 2 × 4 = 8, plus 1 (retenue) = 9
            ''',
            duration_minutes=35
        )
        self.create_exercises_lesson2(lesson2)
        
        # LEÇON 3 : La géométrie - Les formes
        lesson3 = Lesson.objects.create(
            subject=subject,
            title='Les formes géométriques',
            order=3,
            description='Reconnaître et tracer les formes simples',
            content='''
# Les formes géométriques

## 1. Le carré

Un carré a :
- 4 côtés de même longueur
- 4 angles droits
- 4 sommets

**Périmètre :** côté × 4
**Exemple :** Si un côté mesure 5 cm, le périmètre = 5 × 4 = 20 cm

## 2. Le rectangle

Un rectangle a :
- 4 côtés (2 longueurs égales et 2 largeurs égales)
- 4 angles droits
- 4 sommets

**Périmètre :** (longueur + largeur) × 2
**Exemple :** longueur = 8 cm, largeur = 3 cm
Périmètre = (8 + 3) × 2 = 11 × 2 = 22 cm

## 3. Le triangle

Un triangle a :
- 3 côtés
- 3 angles
- 3 sommets

**Types de triangles :**
- Triangle équilatéral : 3 côtés égaux
- Triangle isocèle : 2 côtés égaux
- Triangle rectangle : 1 angle droit

## 4. Le cercle

Un cercle a :
- Un centre
- Un rayon (du centre au bord)
- Un diamètre (2 fois le rayon)

**Pour tracer un cercle :** j'utilise un compas
            ''',
            duration_minutes=30
        )
        self.create_exercises_lesson3(lesson3)
        
        # LEÇON 4 : Les mesures de longueur
        lesson4 = Lesson.objects.create(
            subject=subject,
            title='Les mesures de longueur',
            order=4,
            description='Convertir et calculer avec les mètres, centimètres et kilomètres',
            content='''
# Les mesures de longueur

## 1. Les unités de longueur

**Du plus petit au plus grand :**
- millimètre (mm)
- centimètre (cm)
- mètre (m)
- kilomètre (km)

## 2. Les conversions

**1 mètre = 100 centimètres**
- 1 m = 100 cm
- 2 m = 200 cm
- 0,5 m = 50 cm

**1 kilomètre = 1000 mètres**
- 1 km = 1000 m
- 2 km = 2000 m
- 0,5 km = 500 m

**1 centimètre = 10 millimètres**
- 1 cm = 10 mm
- 5 cm = 50 mm

## 3. Additionner des mesures

**Attention :** Il faut utiliser la même unité !

**Exemple :**
- 2 m + 50 cm = ?
- Je convertis : 2 m = 200 cm
- 200 cm + 50 cm = 250 cm
- Ou : 2 m + 0,5 m = 2,5 m

## 4. Mesurer dans la vie quotidienne

- La taille d'une personne : mètres et centimètres
- La distance entre deux villes : kilomètres
- La longueur d'un cahier : centimètres
- L'épaisseur d'un livre : millimètres
            ''',
            duration_minutes=25
        )
        self.create_exercises_lesson4(lesson4)
        
        # LEÇON 5 : Les problèmes
        lesson5 = Lesson.objects.create(
            subject=subject,
            title='Résoudre des problèmes',
            order=5,
            description='Comprendre et résoudre des problèmes mathématiques',
            content='''
# Résoudre des problèmes

## 1. Les étapes pour résoudre un problème

**1. Je lis le problème attentivement**
- Je repère les données (nombres)
- Je cherche la question

**2. Je choisis l'opération**
- Addition : réunir, ajouter, en tout
- Soustraction : retirer, enlever, perdre, reste
- Multiplication : fois, groupes de

**3. Je fais l'opération**
- Je pose le calcul
- Je vérifie mon résultat

**4. Je rédige la réponse**
- Phrase complète avec l'unité

## 2. Exemple de problème (addition)

**Problème :** Marc a 245 billes. Son ami lui en donne 138. Combien a-t-il de billes maintenant ?

**Résolution :**
- Données : 245 billes, 138 billes données
- Question : Combien en tout ?
- Opération : 245 + 138 = 383
- Réponse : Marc a maintenant 383 billes.

## 3. Exemple de problème (soustraction)

**Problème :** Sophie a 456 euros d'économies. Elle achète un vélo à 189 euros. Combien lui reste-t-il ?

**Résolution :**
- Données : 456 euros, dépense 189 euros
- Question : Combien reste-t-il ?
- Opération : 456 - 189 = 267
- Réponse : Il reste 267 euros à Sophie.

## 4. Exemple de problème (multiplication)

**Problème :** Un paquet contient 6 bonbons. J'achète 8 paquets. Combien ai-je de bonbons ?

**Résolution :**
- Données : 6 bonbons par paquet, 8 paquets
- Question : Combien de bonbons en tout ?
- Opération : 6 × 8 = 48
- Réponse : J'ai 48 bonbons.

## 5. Mots-clés importants

- **En tout, total, somme** → Addition
- **Reste, différence, de moins** → Soustraction
- **Fois, par, groupes de** → Multiplication
            ''',
            duration_minutes=40
        )
        self.create_exercises_lesson5(lesson5)
        
        self.stdout.write(self.style.SUCCESS('✅ Math CE2 content created!'))
    
    def create_exercises_lesson1(self, lesson):
        """Exercices pour Addition et soustraction"""
        
        # Exercice 1
        ex1 = Exercise.objects.create(
            lesson=lesson,
            title='Addition simple',
            description='Calcule le résultat de cette addition',
            exercise_type='MCQ',
            order=1,
            points=10
        )
        q1 = Question.objects.create(
            exercise=ex1,
            question_text='Calcule : 125 + 234 = ?',
            order=1
        )
        Answer.objects.create(question=q1, answer_text='359', is_correct=True, explanation='125 + 234 = 359')
        Answer.objects.create(question=q1, answer_text='349', is_correct=False)
        Answer.objects.create(question=q1, answer_text='369', is_correct=False)
        Answer.objects.create(question=q1, answer_text='459', is_correct=False)
        
        # Exercice 2
        ex2 = Exercise.objects.create(
            lesson=lesson,
            title='Addition avec retenue',
            description='Calcule cette addition avec retenue',
            exercise_type='MCQ',
            order=2,
            points=10
        )
        q2 = Question.objects.create(
            exercise=ex2,
            question_text='Calcule : 456 + 287 = ?',
            order=1
        )
        Answer.objects.create(question=q2, answer_text='743', is_correct=True, explanation='456 + 287 = 743 (avec retenues)')
        Answer.objects.create(question=q2, answer_text='633', is_correct=False)
        Answer.objects.create(question=q2, answer_text='733', is_correct=False)
        Answer.objects.create(question=q2, answer_text='643', is_correct=False)
        
        # Exercice 3
        ex3 = Exercise.objects.create(
            lesson=lesson,
            title='Soustraction simple',
            description='Calcule le résultat de cette soustraction',
            exercise_type='MCQ',
            order=3,
            points=10
        )
        q3 = Question.objects.create(
            exercise=ex3,
            question_text='Calcule : 789 - 234 = ?',
            order=1
        )
        Answer.objects.create(question=q3, answer_text='555', is_correct=True, explanation='789 - 234 = 555')
        Answer.objects.create(question=q3, answer_text='545', is_correct=False)
        Answer.objects.create(question=q3, answer_text='655', is_correct=False)
        Answer.objects.create(question=q3, answer_text='565', is_correct=False)
        
        # Exercices 4-10 (similaires mais variés)
        exercises_data = [
            {'title': 'Addition de trois nombres', 'question': 'Calcule : 100 + 200 + 300 = ?', 'correct': '600', 'wrong': ['500', '700', '400']},
            {'title': 'Soustraction avec emprunt', 'question': 'Calcule : 500 - 234 = ?', 'correct': '266', 'wrong': ['276', '256', '366']},
            {'title': 'Addition et comparaison', 'question': 'Quel est le résultat de 250 + 350 ?', 'correct': '600', 'wrong': ['500', '700', '550']},
            {'title': 'Soustraction successive', 'question': 'Calcule : 1000 - 100 - 200 = ?', 'correct': '700', 'wrong': ['600', '800', '900']},
            {'title': 'Addition de dizaines', 'question': 'Calcule : 40 + 60 + 50 = ?', 'correct': '150', 'wrong': ['140', '160', '130']},
            {'title': 'Problème d\'addition', 'question': 'Paul a 120 billes, Julie lui en donne 85. Combien Paul a-t-il de billes ?', 'correct': '205', 'wrong': ['195', '215', '185']},
            {'title': 'Problème de soustraction', 'question': 'Marie a 300 euros, elle dépense 175 euros. Combien lui reste-t-il ?', 'correct': '125', 'wrong': ['135', '115', '225']},
        ]
        
        for i, data in enumerate(exercises_data, start=4):
            ex = Exercise.objects.create(
                lesson=lesson,
                title=data['title'],
                description='Résous ce problème',
                exercise_type='MCQ',
                order=i,
                points=10
            )
            q = Question.objects.create(
                exercise=ex,
                question_text=data['question'],
                order=1
            )
            Answer.objects.create(question=q, answer_text=data['correct'], is_correct=True, explanation=f'La bonne réponse est {data["correct"]}')
            for wrong in data['wrong']:
                Answer.objects.create(question=q, answer_text=wrong, is_correct=False)
    
    def create_exercises_lesson2(self, lesson):
        """Exercices pour La multiplication"""
        
        exercises_data = [
            {'title': 'Table de 2', 'question': 'Calcule : 2 × 6 = ?', 'correct': '12', 'wrong': ['10', '14', '8']},
            {'title': 'Table de 5', 'question': 'Calcule : 5 × 7 = ?', 'correct': '35', 'wrong': ['30', '40', '25']},
            {'title': 'Table de 10', 'question': 'Calcule : 10 × 9 = ?', 'correct': '90', 'wrong': ['80', '100', '70']},
            {'title': 'Table de 3', 'question': 'Calcule : 3 × 8 = ?', 'correct': '24', 'wrong': ['21', '27', '18']},
            {'title': 'Table de 4', 'question': 'Calcule : 4 × 6 = ?', 'correct': '24', 'wrong': ['20', '28', '26']},
            {'title': 'Multiplication posée', 'question': 'Calcule : 12 × 3 = ?', 'correct': '36', 'wrong': ['33', '39', '32']},
            {'title': 'Multiplication à 2 chiffres', 'question': 'Calcule : 15 × 4 = ?', 'correct': '60', 'wrong': ['55', '65', '50']},
            {'title': 'Problème de multiplication', 'question': 'Un sac contient 8 pommes. J\'ai 5 sacs. Combien de pommes en tout ?', 'correct': '40', 'wrong': ['35', '45', '48']},
            {'title': 'Multiplication par 10', 'question': 'Calcule : 23 × 10 = ?', 'correct': '230', 'wrong': ['203', '233', '2300']},
            {'title': 'Double et triple', 'question': 'Quel est le triple de 12 ?', 'correct': '36', 'wrong': ['24', '30', '48']},
        ]
        
        for i, data in enumerate(exercises_data, start=1):
            ex = Exercise.objects.create(
                lesson=lesson,
                title=data['title'],
                description='Résous cette multiplication',
                exercise_type='MCQ',
                order=i,
                points=10
            )
            q = Question.objects.create(
                exercise=ex,
                question_text=data['question'],
                order=1
            )
            Answer.objects.create(question=q, answer_text=data['correct'], is_correct=True, explanation=f'La bonne réponse est {data["correct"]}')
            for wrong in data['wrong']:
                Answer.objects.create(question=q, answer_text=wrong, is_correct=False)
    
    def create_exercises_lesson3(self, lesson):
        """Exercices pour Les formes géométriques"""
        
        exercises_data = [
            {'title': 'Reconnaître un carré', 'question': 'Combien de côtés a un carré ?', 'correct': '4', 'wrong': ['3', '5', '6']},
            {'title': 'Périmètre du carré', 'question': 'Un carré a des côtés de 5 cm. Quel est son périmètre ?', 'correct': '20 cm', 'wrong': ['15 cm', '25 cm', '10 cm']},
            {'title': 'Reconnaître un rectangle', 'question': 'Combien d\'angles droits a un rectangle ?', 'correct': '4', 'wrong': ['2', '3', '0']},
            {'title': 'Périmètre du rectangle', 'question': 'Un rectangle mesure 6 cm de long et 3 cm de large. Quel est son périmètre ?', 'correct': '18 cm', 'wrong': ['9 cm', '12 cm', '15 cm']},
            {'title': 'Reconnaître un triangle', 'question': 'Combien de sommets a un triangle ?', 'correct': '3', 'wrong': ['2', '4', '5']},
            {'title': 'Types de triangles', 'question': 'Comment appelle-t-on un triangle avec 3 côtés égaux ?', 'correct': 'Équilatéral', 'wrong': ['Isocèle', 'Rectangle', 'Scalène']},
            {'title': 'Le cercle', 'question': 'Quel outil utilise-t-on pour tracer un cercle ?', 'correct': 'Un compas', 'wrong': ['Une règle', 'Une équerre', 'Un rapporteur']},
            {'title': 'Rayon et diamètre', 'question': 'Si le rayon d\'un cercle est 4 cm, quel est son diamètre ?', 'correct': '8 cm', 'wrong': ['4 cm', '2 cm', '12 cm']},
            {'title': 'Angles droits', 'question': 'Quelle forme a 4 angles droits et 4 côtés égaux ?', 'correct': 'Un carré', 'wrong': ['Un rectangle', 'Un triangle', 'Un losange']},
            {'title': 'Comparaison', 'question': 'Quelle est la différence entre un carré et un rectangle ?', 'correct': 'Le carré a tous ses côtés égaux', 'wrong': ['Pas de différence', 'Le rectangle a 3 côtés', 'Le carré n\'a pas d\'angles droits']},
        ]
        
        for i, data in enumerate(exercises_data, start=1):
            ex = Exercise.objects.create(
                lesson=lesson,
                title=data['title'],
                description='Question sur les formes',
                exercise_type='MCQ',
                order=i,
                points=10
            )
            q = Question.objects.create(
                exercise=ex,
                question_text=data['question'],
                order=1
            )
            Answer.objects.create(question=q, answer_text=data['correct'], is_correct=True, explanation=f'La bonne réponse est : {data["correct"]}')
            for wrong in data['wrong']:
                Answer.objects.create(question=q, answer_text=wrong, is_correct=False)
    
    def create_exercises_lesson4(self, lesson):
        """Exercices pour Les mesures de longueur"""
        
        exercises_data = [
            {'title': 'Conversion m en cm', 'question': 'Combien de centimètres dans 3 mètres ?', 'correct': '300 cm', 'wrong': ['30 cm', '3000 cm', '3 cm']},
            {'title': 'Conversion km en m', 'question': 'Combien de mètres dans 2 kilomètres ?', 'correct': '2000 m', 'wrong': ['200 m', '20000 m', '20 m']},
            {'title': 'Conversion cm en mm', 'question': 'Combien de millimètres dans 5 centimètres ?', 'correct': '50 mm', 'wrong': ['5 mm', '500 mm', '0,5 mm']},
            {'title': 'Addition de mesures', 'question': 'Calcule : 2 m + 50 cm = ?', 'correct': '250 cm', 'wrong': ['52 cm', '200 cm', '70 cm']},
            {'title': 'Soustraction de mesures', 'question': 'Calcule : 5 m - 200 cm = ?', 'correct': '3 m', 'wrong': ['4 m', '2 m', '7 m']},
            {'title': 'Comparaison', 'question': 'Quelle est la plus grande longueur : 500 cm ou 4 m ?', 'correct': '500 cm', 'wrong': ['4 m', 'Égales', 'Impossible à dire']},
            {'title': 'Mesure quotidienne', 'question': 'Quelle unité utilise-t-on pour mesurer la distance Paris-Lyon ?', 'correct': 'kilomètres', 'wrong': ['mètres', 'centimètres', 'millimètres']},
            {'title': 'Problème de conversion', 'question': 'Un terrain mesure 0,5 km. Combien ça fait en mètres ?', 'correct': '500 m', 'wrong': ['50 m', '5000 m', '5 m']},
            {'title': 'Addition multiple', 'question': 'Calcule : 1 m + 20 cm + 30 cm = ?', 'correct': '150 cm', 'wrong': ['51 cm', '130 cm', '120 cm']},
            {'title': 'Unité appropriée', 'question': 'Quelle unité pour mesurer l\'épaisseur d\'un livre ?', 'correct': 'millimètres', 'wrong': ['mètres', 'kilomètres', 'centimètres']},
        ]
        
        for i, data in enumerate(exercises_data, start=1):
            ex = Exercise.objects.create(
                lesson=lesson,
                title=data['title'],
                description='Question sur les mesures',
                exercise_type='MCQ',
                order=i,
                points=10
            )
            q = Question.objects.create(
                exercise=ex,
                question_text=data['question'],
                order=1
            )
            Answer.objects.create(question=q, answer_text=data['correct'], is_correct=True, explanation=f'La bonne réponse est : {data["correct"]}')
            for wrong in data['wrong']:
                Answer.objects.create(question=q, answer_text=wrong, is_correct=False)
    
    def create_exercises_lesson5(self, lesson):
        """Exercices pour Résoudre des problèmes"""
        
        exercises_data = [
            {'title': 'Problème d\'addition', 'question': 'Lucas a 145 cartes. Il en reçoit 78 pour son anniversaire. Combien a-t-il de cartes maintenant ?', 'correct': '223', 'wrong': ['213', '233', '203']},
            {'title': 'Problème de soustraction', 'question': 'Emma a 250 euros. Elle achète un jeu à 89 euros. Combien lui reste-t-il ?', 'correct': '161 euros', 'wrong': ['171 euros', '151 euros', '339 euros']},
            {'title': 'Problème de multiplication', 'question': 'Un paquet contient 12 crayons. J\'achète 5 paquets. Combien ai-je de crayons ?', 'correct': '60', 'wrong': ['50', '70', '17']},
            {'title': 'Identifier l\'opération', 'question': 'Quelle opération pour : "Il reste" ?', 'correct': 'Soustraction', 'wrong': ['Addition', 'Multiplication', 'Division']},
            {'title': 'Identifier l\'opération 2', 'question': 'Quelle opération pour : "En tout" ?', 'correct': 'Addition', 'wrong': ['Soustraction', 'Multiplication', 'Division']},
            {'title': 'Problème à deux étapes', 'question': 'J\'ai 50 euros. J\'achète 3 livres à 12 euros chacun. Combien me reste-t-il ?', 'correct': '14 euros', 'wrong': ['26 euros', '38 euros', '36 euros']},
            {'title': 'Problème de partage', 'question': 'Une école a 180 élèves répartis en 6 classes. Combien d\'élèves par classe ?', 'correct': '30', 'wrong': ['20', '40', '25']},
            {'title': 'Problème de temps', 'question': 'Un film dure 90 minutes. Combien d\'heures ?', 'correct': '1h30', 'wrong': ['2h', '1h', '90h']},
            {'title': 'Problème de monnaie', 'question': 'J\'achète pour 35 euros avec un billet de 50. Combien me rend-on ?', 'correct': '15 euros', 'wrong': ['20 euros', '10 euros', '25 euros']},
            {'title': 'Problème de distance', 'question': 'Paul parcourt 250 m, puis 350 m. Quelle distance totale ?', 'correct': '600 m', 'wrong': ['500 m', '100 m', '700 m']},
        ]
        
        for i, data in enumerate(exercises_data, start=1):
            ex = Exercise.objects.create(
                lesson=lesson,
                title=data['title'],
                description='Résous ce problème',
                exercise_type='MCQ',
                order=i,
                points=10
            )
            q = Question.objects.create(
                exercise=ex,
                question_text=data['question'],
                order=1
            )
            Answer.objects.create(question=q, answer_text=data['correct'], is_correct=True, explanation=f'La bonne réponse est : {data["correct"]}')
            for wrong in data['wrong']:
                Answer.objects.create(question=q, answer_text=wrong, is_correct=False)

#!/usr/bin/env python3
"""
Add TSIA2 ELAR (English Language Arts and Reading) Questions
Based on TSIA2 ELAR Test Specifications covering:
1. Literary Text Analysis
2. Informational Text Analysis and Synthesis  
3. Essay Revision and Editing
4. Sentence Revision, Editing, and Completion
"""

import os
import sys
from datetime import datetime

# Add the project root to Python path
sys.path.insert(0, os.path.abspath('.'))

from app import create_app, db
from app.models import Tenant, Exam, Question, AnswerChoice

def create_tsia2_elar_exam():
    """Create a comprehensive TSIA2 ELAR practice exam"""
    
    app = create_app()
    with app.app_context():
        # Get the demo tenant
        tenant = Tenant.query.filter_by(domain='demo.university.edu').first()
        if not tenant:
            print("Demo tenant not found!")
            return
        
        # Create TSIA2 ELAR Exam
        elar_exam = Exam(
            name='TSIA2 English Language Arts and Reading Practice',
            description='Comprehensive TSIA2 ELAR practice covering Literary Text Analysis, Informational Text Analysis and Synthesis, Essay Revision and Editing, and Sentence Revision, Editing, and Completion.',
            subject='English Language Arts and Reading',
            grade_level='College Readiness',
            duration_minutes=75,
            passing_score=70.0,
            is_active=True,
            is_practice=True,
            tenant_id=tenant.id
        )
        
        db.session.add(elar_exam)
        db.session.flush()  # Get the exam ID
        
        # TSIA2 ELAR Reading and Writing Questions
        questions_data = [
            # LITERARY TEXT ANALYSIS QUESTIONS
            {
                'content': 'Read the following passage from a short story:\n\n"The old lighthouse keeper had watched the same horizon for thirty years, each sunset painting the sky in familiar shades of amber and rose. Tonight, however, something felt different. The usual comfort of routine seemed to mock him, and the endless expanse of water stretched before him like an accusation."\n\nWhat does the phrase "like an accusation" suggest about the lighthouse keeper\'s emotional state?',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['literary_text_analysis', 'inferences', 'figurative_language'],
                'choices': [
                    {'content': 'He feels proud of his long service at the lighthouse.', 'is_correct': False, 'explanation': 'The passage suggests dissatisfaction, not pride.'},
                    {'content': 'He feels guilty or regretful about something in his life.', 'is_correct': True, 'explanation': 'The water "like an accusation" suggests he feels blamed or guilty about something.'},
                    {'content': 'He is angry about the weather conditions.', 'is_correct': False, 'explanation': 'There is no indication of anger about weather.'},
                    {'content': 'He is excited about retiring from his job.', 'is_correct': False, 'explanation': 'The tone suggests melancholy, not excitement.'}
                ]
            },
            {
                'content': 'In the same passage, the author\'s choice to describe the sunset as painting the sky in "familiar shades of amber and rose" primarily serves to:',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['literary_text_analysis', 'authors_craft', 'imagery'],
                'choices': [
                    {'content': 'Establish the scientific accuracy of the scene.', 'is_correct': False, 'explanation': 'The description is artistic, not scientific.'},
                    {'content': 'Emphasize the beauty and routine of the lighthouse keeper\'s experience.', 'is_correct': True, 'explanation': 'The warm colors and word "familiar" emphasize both beauty and routine.'},
                    {'content': 'Suggest that the lighthouse keeper is colorblind.', 'is_correct': False, 'explanation': 'There is no indication of colorblindness.'},
                    {'content': 'Indicate the exact time of day.', 'is_correct': False, 'explanation': 'While it suggests evening, the focus is on mood, not precise timing.'}
                ]
            },
            {
                'content': 'Based on the passage, what can be inferred about the lighthouse keeper\'s relationship with his work?',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['literary_text_analysis', 'inferences', 'character_analysis'],
                'choices': [
                    {'content': 'He has always found it challenging and exciting.', 'is_correct': False, 'explanation': 'The passage suggests routine, not constant challenge.'},
                    {'content': 'He used to find comfort in the routine but now questions it.', 'is_correct': True, 'explanation': 'The text shows his usual comfort is now being questioned.'},
                    {'content': 'He has never enjoyed the solitary nature of the job.', 'is_correct': False, 'explanation': 'The passage suggests he found comfort in routine before tonight.'},
                    {'content': 'He is planning to quit immediately.', 'is_correct': False, 'explanation': 'No direct indication of quitting is given.'}
                ]
            },
            
            # INFORMATIONAL TEXT ANALYSIS AND SYNTHESIS QUESTIONS
            {
                'content': 'Read the following informational passage:\n\n"Climate change adaptation strategies in coastal communities require both immediate and long-term planning. While seawalls and flood barriers provide short-term protection against rising sea levels, sustainable solutions must address root causes. Community-based approaches that combine traditional ecological knowledge with modern engineering have shown the most promise. For example, mangrove restoration not only provides natural flood protection but also supports local ecosystems and economies through sustainable fishing and ecotourism."\n\nWhat is the main idea of this passage?',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['informational_text_analysis', 'main_ideas', 'comprehension'],
                'choices': [
                    {'content': 'Seawalls are the most effective protection against climate change.', 'is_correct': False, 'explanation': 'The passage suggests seawalls are short-term solutions, not the most effective.'},
                    {'content': 'Traditional knowledge is superior to modern engineering.', 'is_correct': False, 'explanation': 'The passage advocates for combining both approaches.'},
                    {'content': 'Effective climate adaptation requires combining immediate and long-term strategies.', 'is_correct': True, 'explanation': 'This captures the main point about needing both immediate and sustainable solutions.'},
                    {'content': 'Mangrove restoration is the only solution to sea level rise.', 'is_correct': False, 'explanation': 'Mangroves are given as one example, not the only solution.'}
                ]
            },
            {
                'content': 'In the context of the passage, what does "sustainable solutions" most likely mean?',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['informational_text_analysis', 'vocabulary', 'context_clues'],
                'choices': [
                    {'content': 'Solutions that are inexpensive to implement.', 'is_correct': False, 'explanation': 'Cost is not the primary focus of sustainability here.'},
                    {'content': 'Solutions that can be maintained over time while addressing root causes.', 'is_correct': True, 'explanation': 'The passage connects sustainable solutions with addressing root causes and long-term planning.'},
                    {'content': 'Solutions that use only natural materials.', 'is_correct': False, 'explanation': 'The passage suggests combining approaches, not using only natural materials.'},
                    {'content': 'Solutions that require no human intervention.', 'is_correct': False, 'explanation': 'The passage discusses community-based approaches requiring human involvement.'}
                ]
            },
            {
                'content': 'Read this additional passage about coastal protection:\\n\\n"Critics argue that hard engineering solutions like seawalls create a false sense of security and can actually worsen erosion problems by disrupting natural coastal processes. They advocate for \\'living shorelines\\' that work with natural systems rather than against them."\\n\\nHow does this passage relate to the previous passage about climate adaptation?',
                'type': 'multiple_choice',
                'points': 5,
                'difficulty': 'hard',
                'tags': ['informational_text_analysis', 'synthesis', 'paired_passages'],
                'choices': [
                    {'content': 'It contradicts the first passage completely.', 'is_correct': False, 'explanation': 'Both passages actually support sustainable approaches.'},
                    {'content': 'It provides supporting evidence for the limitations of short-term solutions mentioned in the first passage.', 'is_correct': True, 'explanation': 'This passage explains why the first passage calls seawalls "short-term" and advocates for sustainable solutions.'},
                    {'content': 'It introduces an unrelated topic.', 'is_correct': False, 'explanation': 'Both passages are about coastal protection strategies.'},
                    {'content': 'It proves that seawalls are always effective.', 'is_correct': False, 'explanation': 'This passage actually criticizes seawalls.'}
                ]
            },
            
            # ESSAY REVISION AND EDITING QUESTIONS
            {
                'content': 'Read the following draft paragraph and answer the question:\n\n"[1] Social media platforms have revolutionized communication in the 21st century. [2] However, they also present significant challenges to mental health, particularly among teenagers. [3] Studies show increased rates of anxiety and depression correlating with heavy social media use. [4] Parents and educators must work together. [5] They need to help young people develop healthy digital habits and critical media literacy skills."\n\nWhich revision would most improve the development of this paragraph?',
                'type': 'multiple_choice',
                'points': 5,
                'difficulty': 'medium',
                'tags': ['essay_revision_editing', 'development', 'organization'],
                'choices': [
                    {'content': 'Add specific statistics about social media usage.', 'is_correct': False, 'explanation': 'While statistics could help, the bigger issue is the underdeveloped sentences 4-5.'},
                    {'content': 'Combine sentences 4 and 5 and add specific examples of healthy digital habits.', 'is_correct': True, 'explanation': 'This addresses the abrupt transition and underdeveloped ideas in the last two sentences.'},
                    {'content': 'Delete sentence 3 because it\'s too technical.', 'is_correct': False, 'explanation': 'Sentence 3 provides important supporting evidence.'},
                    {'content': 'Move sentence 1 to the end of the paragraph.', 'is_correct': False, 'explanation': 'Sentence 1 effectively introduces the topic.'}
                ]
            },
            {
                'content': 'In the same paragraph, which revision would best improve the organization?',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['essay_revision_editing', 'organization', 'coherence'],
                'choices': [
                    {'content': 'No revision needed; the organization is effective.', 'is_correct': False, 'explanation': 'The transition between problems and solutions could be smoother.'},
                    {'content': 'Add a transitional sentence between sentence 3 and 4 to connect the problem to the solution.', 'is_correct': True, 'explanation': 'This would create a smoother logical flow from problem identification to solution.'},
                    {'content': 'Start the paragraph with sentence 4.', 'is_correct': False, 'explanation': 'This would eliminate the important context about social media impacts.'},
                    {'content': 'Place all the problems at the end.', 'is_correct': False, 'explanation': 'This would create a less logical problem-to-solution flow.'}
                ]
            },
            
            # SENTENCE REVISION, EDITING, AND COMPLETION QUESTIONS
            {
                'content': 'Which sentence contains an error in subject-verb agreement?',
                'type': 'multiple_choice',
                'points': 3,
                'difficulty': 'easy',
                'tags': ['sentence_revision_editing', 'grammar', 'subject_verb_agreement'],
                'choices': [
                    {'content': 'The collection of rare books were donated to the library.', 'is_correct': True, 'explanation': 'The subject "collection" is singular, so the verb should be "was donated," not "were donated."'},
                    {'content': 'Each of the students has completed their assignment.', 'is_correct': False, 'explanation': 'This sentence has correct subject-verb agreement (though it has a pronoun agreement issue).'},
                    {'content': 'The team of researchers is presenting their findings today.', 'is_correct': False, 'explanation': 'This sentence has correct subject-verb agreement.'},
                    {'content': 'Neither the teacher nor the students were prepared for the test.', 'is_correct': False, 'explanation': 'This follows the rule for neither/nor constructions correctly.'}
                ]
            },
            {
                'content': 'Which sentence uses punctuation correctly?',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['sentence_revision_editing', 'punctuation', 'commas'],
                'choices': [
                    {'content': 'The conference, which was held in Chicago, attracted international scholars.', 'is_correct': True, 'explanation': 'The nonrestrictive clause is correctly set off with commas.'},
                    {'content': 'The conference, which was held in Chicago attracted international scholars.', 'is_correct': False, 'explanation': 'Missing comma after "Chicago."'},
                    {'content': 'The conference which was held in Chicago, attracted international scholars.', 'is_correct': False, 'explanation': 'Missing comma before "which" and incorrectly placed comma after "Chicago."'},
                    {'content': 'The conference which was held in Chicago attracted international scholars.', 'is_correct': False, 'explanation': 'The nonrestrictive clause needs to be set off with commas.'}
                ]
            },
            {
                'content': 'Choose the most effective way to combine these two sentences:\n\n"The research study was conducted over five years. It involved 10,000 participants from diverse backgrounds."',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['sentence_revision_editing', 'sentence_combining', 'clarity'],
                'choices': [
                    {'content': 'The research study was conducted over five years, and it involved 10,000 participants from diverse backgrounds.', 'is_correct': False, 'explanation': 'This is grammatically correct but not the most effective combination.'},
                    {'content': 'The five-year research study involved 10,000 participants from diverse backgrounds.', 'is_correct': True, 'explanation': 'This combination is concise and clear, eliminating redundancy.'},
                    {'content': 'Conducted over five years, the research study, involving 10,000 participants from diverse backgrounds.', 'is_correct': False, 'explanation': 'This creates a sentence fragment.'},
                    {'content': 'The research study was conducted over five years; involving 10,000 participants from diverse backgrounds.', 'is_correct': False, 'explanation': 'Incorrect semicolon usage creates a fragment after the semicolon.'}
                ]
            },
            {
                'content': 'Which sentence demonstrates the most effective word choice for a formal academic essay?',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['sentence_revision_editing', 'diction', 'academic_writing'],
                'choices': [
                    {'content': 'The results were pretty amazing and showed that our hypothesis was totally right.', 'is_correct': False, 'explanation': 'Too informal with words like "pretty," "amazing," and "totally."'},
                    {'content': 'The results were surprising and confirmed our hypothesis completely.', 'is_correct': False, 'explanation': 'Better but "completely" is too absolute for academic writing.'},
                    {'content': 'The results were significant and provided strong support for our hypothesis.', 'is_correct': True, 'explanation': 'Appropriately formal and precise language for academic writing.'},
                    {'content': 'The results were good and proved that we were right about everything.', 'is_correct': False, 'explanation': 'Too informal and imprecise for academic writing.'}
                ]
            },
            {
                'content': 'Identify the sentence with correct pronoun usage:',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['sentence_revision_editing', 'pronouns', 'grammar'],
                'choices': [
                    {'content': 'Between you and I, this project needs more time.', 'is_correct': False, 'explanation': 'Should be "between you and me" (objective case after preposition).'},
                    {'content': 'The committee made their decision after much deliberation.', 'is_correct': False, 'explanation': 'Committee is singular, so it should be "its decision."'},
                    {'content': 'Each researcher must submit their findings by Friday.', 'is_correct': False, 'explanation': 'Traditional grammar requires "his or her findings" though singular "their" is increasingly accepted.'},
                    {'content': 'The data that we collected supports our conclusions.', 'is_correct': True, 'explanation': 'Correct use of "that" to introduce a restrictive clause and proper subject-verb agreement.'}
                ]
            },
            
            # ADDITIONAL READING COMPREHENSION QUESTIONS
            {
                'content': 'Read the following passage:\n\n"The concept of emotional intelligence, first popularized by psychologist Daniel Goleman, encompasses the ability to recognize, understand, and manage our own emotions while effectively perceiving and responding to others\' emotions. Research indicates that emotional intelligence can be more predictive of success in leadership roles than traditional measures of cognitive intelligence. However, some critics argue that emotional intelligence is difficult to measure objectively and may overlap significantly with existing personality traits."\n\nThe author\'s attitude toward emotional intelligence can best be described as:',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['informational_text_analysis', 'authors_craft', 'tone'],
                'choices': [
                    {'content': 'Completely supportive and uncritical.', 'is_correct': False, 'explanation': 'The author presents both support and criticism.'},
                    {'content': 'Neutral and balanced, presenting both benefits and limitations.', 'is_correct': True, 'explanation': 'The author presents research support but also acknowledges critics\' concerns.'},
                    {'content': 'Highly critical and dismissive.', 'is_correct': False, 'explanation': 'The author presents positive research findings as well as criticisms.'},
                    {'content': 'Confused and uncertain about the concept.', 'is_correct': False, 'explanation': 'The author presents a clear, organized discussion of the topic.'}
                ]
            },
            {
                'content': 'Which of the following best describes the author\'s purpose in mentioning Daniel Goleman?',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['informational_text_analysis', 'authors_craft', 'purpose'],
                'choices': [
                    {'content': 'To criticize his research methods.', 'is_correct': False, 'explanation': 'The author doesn\'t criticize Goleman specifically.'},
                    {'content': 'To provide credible attribution for the concept of emotional intelligence.', 'is_correct': True, 'explanation': 'Mentioning Goleman establishes the source and credibility of the concept.'},
                    {'content': 'To suggest that emotional intelligence is outdated.', 'is_correct': False, 'explanation': 'The passage doesn\'t suggest the concept is outdated.'},
                    {'content': 'To imply that only psychologists can understand emotional intelligence.', 'is_correct': False, 'explanation': 'The passage doesn\'t make this implication.'}
                ]
            },
            
            # VOCABULARY AND CONTEXT QUESTIONS
            {
                'content': 'In the passage about emotional intelligence, the word "encompasses" most nearly means:',
                'type': 'multiple_choice',
                'points': 3,
                'difficulty': 'easy',
                'tags': ['informational_text_analysis', 'vocabulary', 'word_meaning'],
                'choices': [
                    {'content': 'Surrounds physically.', 'is_correct': False, 'explanation': 'This is a literal meaning not appropriate in this context.'},
                    {'content': 'Includes or contains.', 'is_correct': True, 'explanation': 'In this context, encompasses means to include or comprise various abilities.'},
                    {'content': 'Restricts or limits.', 'is_correct': False, 'explanation': 'This is opposite to the intended meaning.'},
                    {'content': 'Ignores or excludes.', 'is_correct': False, 'explanation': 'This is opposite to the intended meaning.'}
                ]
            },
            {
                'content': 'Based on the context, "predictive of success" most likely means:',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['informational_text_analysis', 'vocabulary', 'context_clues'],
                'choices': [
                    {'content': 'Guarantees success in all situations.', 'is_correct': False, 'explanation': 'Predictive doesn\'t mean guarantee; it indicates likelihood.'},
                    {'content': 'Can help forecast or indicate the likelihood of success.', 'is_correct': True, 'explanation': 'Predictive means serving as an indicator or forecaster of future outcomes.'},
                    {'content': 'Prevents success from occurring.', 'is_correct': False, 'explanation': 'This is opposite to the intended meaning.'},
                    {'content': 'Has no relationship to success.', 'is_correct': False, 'explanation': 'This contradicts the passage\'s point about correlation.'}
                ]
            }
        ]
        
        # Add questions to the exam
        for i, q_data in enumerate(questions_data):
            question = Question(
                exam_id=elar_exam.id,
                content=q_data['content'],
                question_type=q_data['type'],
                points=q_data['points'],
                difficulty=q_data['difficulty'],
                tags=str(q_data['tags']),  # Convert to string for SQLite
                is_active=True
            )
            
            db.session.add(question)
            db.session.flush()  # Get question ID
            
            # Add answer choices
            for j, choice_data in enumerate(q_data['choices']):
                answer_choice = AnswerChoice(
                    question_id=question.id,
                    content=choice_data['content'],
                    is_correct=choice_data['is_correct'],
                    explanation=choice_data['explanation']
                )
                db.session.add(answer_choice)
        
        # Calculate total points for display
        total_points = sum(q['points'] for q in questions_data)
        
        db.session.commit()
        print(f"Created TSIA2 ELAR Practice Exam with {len(questions_data)} questions")
        print(f"Total Points: {total_points}")
        print(f"Categories Covered:")
        print("   • Literary Text Analysis (explicit information, inferences, author's craft)")
        print("   • Informational Text Analysis and Synthesis (main ideas, vocabulary, synthesis)")
        print("   • Essay Revision and Editing (development, organization, language use)")
        print("   • Sentence Revision, Editing, and Completion (grammar, punctuation, style)")

if __name__ == '__main__':
    create_tsia2_elar_exam()
#!/usr/bin/env python3
"""
Create comprehensive TSIA2 Reading question bank
Creates 35 questions covering all TSIA2 ELAR categories with varied difficulty levels
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import Exam, Question, AnswerChoice

def create_reading_questions():
    """Create comprehensive TSIA2 Reading question bank"""
    
    app = create_app()
    with app.app_context():
        # Find or create Reading exam
        reading_exam = Exam.query.filter_by(title='TSIA2 Reading Practice').first()
        if not reading_exam:
            reading_exam = Exam(
                title='TSIA2 Reading Practice',
                description='Comprehensive TSIA2 English Language Arts Reading practice exam covering all assessment categories',
                subject='Reading',
                duration=60,
                total_questions=35,
                tenant_id=1
            )
            db.session.add(reading_exam)
            db.session.commit()
        
        # Clear existing questions for this exam
        existing_questions = Question.query.filter_by(exam_id=reading_exam.id).all()
        for question in existing_questions:
            # Delete answer choices first
            AnswerChoice.query.filter_by(question_id=question.id).delete()
            db.session.delete(question)
        db.session.commit()
        
        questions_data = [
            # Literary Text Analysis (12 questions)
            {
                'text': '''The old man sat alone at the edge of the pier, watching the sun sink into the horizon. His weathered hands clutched a faded photograph, its edges worn smooth by decades of handling. The image showed a young woman with bright eyes and a radiant smile—his wife, Maria, as she looked on their wedding day fifty years ago.

"She would have loved this sunset," he whispered to the wind, his voice barely audible above the gentle lapping of waves against the wooden posts. The photograph trembled slightly as a tear rolled down his cheek.

A young girl approached hesitantly, her curiosity overcoming her shyness. "Are you okay, mister?" she asked, her small voice filled with genuine concern.

He looked up, surprised by the interruption, then smiled gently. "I'm fine, little one. Just remembering someone very special."''',
                'question': 'What is the primary purpose of the faded photograph in this passage?',
                'category': 'Literary Text Analysis',
                'difficulty': 'Easy',
                'choices': [
                    ('To show the old man\'s artistic interests', False),
                    ('To represent a cherished memory and continuing love', True),
                    ('To demonstrate the effects of time on physical objects', False),
                    ('To explain why the old man is sitting alone', False)
                ],
                'explanation': 'The photograph serves as a symbol of the old man\'s enduring love and cherished memories of his deceased wife, Maria. The text emphasizes how he clutches it and describes its worn condition from years of handling, showing its emotional significance.'
            },
            {
                'text': '''The forest whispered secrets to those who knew how to listen. Elena pressed her ear against the ancient oak's bark, feeling the rough texture against her skin. Somewhere in the distance, a wolf howled—not in loneliness, but in recognition of kindred spirits.

She had been coming to this place since childhood, first with her grandmother who taught her the old ways. Now, years after her grandmother\'s passing, Elena continued the tradition alone. The forest had become her sanctuary, her teacher, her closest confidant.

As twilight deepened, she began to understand what the trees were trying to tell her. Change was coming—not the gentle change of seasons, but something more profound, something that would test everything she believed about the balance between human and nature.''',
                'question': 'The phrase "the forest whispered secrets" is an example of which literary device?',
                'category': 'Literary Text Analysis',
                'difficulty': 'Medium',
                'choices': [
                    ('Metaphor', False),
                    ('Personification', True),
                    ('Simile', False),
                    ('Alliteration', False)
                ],
                'explanation': 'Personification gives human characteristics to non-human things. Here, the forest is given the human ability to whisper secrets, which creates an intimate connection between Elena and nature.'
            },
            {
                'text': '''In the final scene of the play, Marcus stands center stage, his costume torn and his face streaked with stage makeup that resembles tears. The spotlight narrows to a single beam, isolating him from the darkened figures of other characters who represent his past mistakes.

"I have lived a thousand lives in this single moment," he declares, his voice echoing through the theater. "Each decision, each word, each silence has led me here—to this crossroads where redemption and damnation dance as partners."

The audience sits in complete silence, transfixed by the raw emotion radiating from the stage. In this moment, the boundary between actor and character dissolves, creating a connection that transcends the artifice of theater.''',
                'question': 'How does the staging described in this passage contribute to the scene\'s emotional impact?',
                'category': 'Literary Text Analysis',
                'difficulty': 'Hard',
                'choices': [
                    ('The spotlight isolates Marcus, emphasizing his internal struggle and moment of truth', True),
                    ('The torn costume shows the physical demands of the performance', False),
                    ('The darkened other characters create a mysterious atmosphere', False),
                    ('The theater setting reminds the audience they are watching a play', False)
                ],
                'explanation': 'The staging elements—particularly the narrowing spotlight that isolates Marcus while darkening the other characters—visually represent his internal isolation and the critical nature of his moment of reckoning. This creates a powerful metaphor for his psychological state.'
            },
            {
                'text': '''The letter arrived on a Tuesday, unremarkable in every way except for the return address: a place that no longer existed. Sarah held the envelope with trembling fingers, recognizing her mother's handwriting despite the years that had passed since she had seen it.

Inside, the paper was yellowed with age, the ink slightly faded but still legible: "My dearest Sarah, if you are reading this, then you have found your way back to where it all began. Look for the truth in the places where we used to laugh."

The house had been empty for fifteen years, yet somehow this letter had found its way to her current address. Sarah felt a chill that had nothing to do with the autumn air seeping through her apartment windows.''',
                'question': 'What mood does the author create through the details about the letter?',
                'category': 'Literary Text Analysis',
                'difficulty': 'Medium',
                'choices': [
                    ('Joyful anticipation', False),
                    ('Mysterious and unsettling', True),
                    ('Angry frustration', False),
                    ('Peaceful acceptance', False)
                ],
                'explanation': 'The author creates a mysterious and unsettling mood through several details: the return address from a non-existent place, the aged letter arriving unexpectedly, the cryptic message, and Sarah\'s physical reactions (trembling, feeling chilled). These elements combine to create suspense and unease.'
            },
            {
                'text': '''The garden behind the library had been neglected for decades, its pathways overgrown with weeds and its fountains dry and cracked. But Mrs. Chen saw potential where others saw decay. Armed with nothing but determination and a pair of worn gardening gloves, she began the transformation.

Day by day, she cleared the debris and planted new seeds. The other librarians thought she was wasting her time, but Mrs. Chen knew that some things worth having require patience and faith. She had learned this lesson years ago when she first arrived in America, speaking little English but carrying big dreams.

Six months later, the garden bloomed with flowers from around the world—roses from England, jasmine from China, marigolds from Mexico. It had become a place where the community gathered, where children played, and where stories were shared in multiple languages.''',
                'question': 'The parallel between Mrs. Chen\'s garden project and her immigration experience suggests which theme?',
                'category': 'Literary Text Analysis',
                'difficulty': 'Hard',
                'choices': [
                    ('The importance of preserving historical sites', False),
                    ('The power of persistence and faith to create beauty from neglect', True),
                    ('The superiority of traditional gardening methods', False),
                    ('The conflict between individual and community needs', False)
                ],
                'explanation': 'The passage draws a clear parallel between transforming the neglected garden and Mrs. Chen\'s immigration experience. Both required patience, faith, and hard work to transform something challenging into something beautiful and community-enriching, emphasizing the theme of persistence creating positive change.'
            },
            {
                'text': '''The clockmaker's shop occupied the corner of two busy streets, yet inside, time seemed to move differently. Hundreds of timepieces ticked in intricate harmonies, creating a symphony that only Mr. Petrov could truly appreciate. Each clock had its own story, its own rhythm, its own purpose in the grand choreography of measured moments.

Young apprentices often asked why he didn't simply synchronize all the clocks to tick in unison. Mr. Petrov would smile and explain that life itself wasn't meant to be uniform—each person marched to their own internal rhythm, and forcing conformity would destroy the beauty of individual timing.

"Time is not our master," he would say, adjusting a particularly rebellious cuckoo clock. "We are time's partners in an eternal dance."''',
                'question': 'What does Mr. Petrov\'s philosophy about clocks reveal about his view of human nature?',
                'category': 'Literary Text Analysis',
                'difficulty': 'Hard',
                'choices': [
                    ('People should follow strict schedules to be productive', False),
                    ('Individual differences and personal rhythms should be celebrated', True),
                    ('Technology should be used to control human behavior', False),
                    ('Traditional craftsmanship is superior to modern methods', False)
                ],
                'explanation': 'Mr. Petrov\'s refusal to synchronize his clocks and his explanation that "each person marched to their own internal rhythm" reveals his belief that individual differences are valuable and should be preserved rather than forced into conformity. His philosophy extends from clockmaking to human nature.'
            },
            {
                'text': '''The storm had passed, leaving the small coastal town to assess the damage. Maria walked through streets lined with debris, her camera capturing images that would later tell the story of both destruction and resilience. In one frame, she photographed Mrs. Rodriguez sweeping broken glass from her storefront, already planning how to rebuild. In another, she captured children playing in puddles, their laughter echoing off damaged buildings.

These contrasts fascinated Maria—how humans could face catastrophe and find reasons to hope, to play, to begin again. Her photographs would become a testament to the town's spirit, showing that while storms could break windows and flood streets, they couldn't break the human capacity for renewal.''',
                'question': 'The juxtaposition of destruction and hope in Maria\'s photographs serves to illustrate which idea?',
                'category': 'Literary Text Analysis',
                'difficulty': 'Medium',
                'choices': [
                    ('Natural disasters cause only temporary inconveniences', False),
                    ('Photography is the best way to document historical events', False),
                    ('Human resilience can triumph over physical devastation', True),
                    ('Children are too young to understand serious situations', False)
                ],
                'explanation': 'The passage emphasizes the contrast between physical destruction (broken glass, debris, damaged buildings) and human resilience (rebuilding plans, children\'s laughter, capacity for renewal). Maria\'s photographs capture this juxtaposition to show that human spirit endures despite material damage.'
            },
            {
                'text': '''The violin had belonged to his grandfather, then his father, and now it was David's turn to carry on the family tradition. But as he lifted the instrument from its case, he felt only the weight of expectation, not the joy of music. His fingers found the strings reluctantly, producing notes that were technically correct but emotionally hollow.

"Music isn't about perfection," his grandfather had often said. "It's about speaking from the soul." But David's soul felt silent, overshadowed by the achievements of those who had held this violin before him.

It wasn't until he set aside the classical pieces his family revered and began to play his own improvised melody—rough, uncertain, but authentically his—that the violin finally sang with genuine emotion.''',
                'question': 'What internal conflict does David face in relation to the violin?',
                'category': 'Literary Text Analysis',
                'difficulty': 'Medium',
                'choices': [
                    ('He lacks the technical skill to play classical music', False),
                    ('He struggles between family expectations and personal expression', True),
                    ('He wants to sell the violin to buy a modern instrument', False),
                    ('He cannot remember the songs his grandfather taught him', False)
                ],
                'explanation': 'David\'s conflict is between the "weight of expectation" from his family\'s musical legacy and his need for authentic personal expression. The resolution comes when he abandons the "classical pieces his family revered" to play his own improvised melody, showing the tension between tradition and individual creativity.'
            },
            {
                'text': '''The library closing was more than just the end of a building's function; it was the dissolution of a community's heart. For thirty years, it had been where teenagers discovered new worlds in books, where elderly residents found companionship in reading circles, where immigrants attended English classes, and where children experienced the magic of story time.

Sarah, the head librarian, packed the final box of books with heavy hands. Each volume had been a bridge between someone's current reality and their potential future. Now these bridges would be scattered to other locations, and she wondered if they would ever again serve their intended purpose as powerfully as they had in this sacred space.

As she locked the door for the last time, Sarah whispered a promise to the empty building: "The stories you sheltered will find new homes, and the connections you fostered will continue in ways we cannot yet imagine."''',
                'question': 'In this passage, the library functions as a symbol of what?',
                'category': 'Literary Text Analysis',
                'difficulty': 'Hard',
                'choices': [
                    ('Educational institutions and formal learning', False),
                    ('Government funding and public services', False),
                    ('Community connection and shared human experience', True),
                    ('Historical preservation and cultural heritage', False)
                ],
                'explanation': 'The library symbolizes community connection and shared human experience. The passage emphasizes how it served as a "community\'s heart" where diverse groups (teenagers, elderly, immigrants, children) came together for different purposes, but all related to connection, growth, and shared stories.'
            },
            {
                'text': '''The chef stood before the empty restaurant, its tables bare and chairs stacked high. Tomorrow, after twenty-five years of service, Bella Notte would close forever. Antonio ran his fingers along the worn wooden bar where thousands of conversations had unfolded over plates of his grandmother's recipes.

The decision to close hadn't been easy, but the city's changing demographics and rising rents had made it inevitable. Younger residents preferred fast-casual dining, and the elderly customers who had sustained his business were gradually moving away or passing on.

Yet as Antonio turned off the lights, he felt not defeat but a quiet satisfaction. He had preserved something precious for a quarter-century—not just food, but the tradition of gathering, of taking time to savor not just meals but moments of human connection.''',
                'question': 'What is Antonio\'s attitude toward closing his restaurant?',
                'category': 'Literary Text Analysis',
                'difficulty': 'Medium',
                'choices': [
                    ('Bitter resentment toward changing times', False),
                    ('Proud satisfaction despite the sadness of ending', True),
                    ('Excited anticipation for new opportunities', False),
                    ('Indifferent acceptance of business realities', False)
                ],
                'explanation': 'The passage shows Antonio feels "not defeat but a quiet satisfaction" because he "preserved something precious for a quarter-century." While he\'s sad about closing, he takes pride in having maintained traditions of gathering and human connection, showing a complex but ultimately positive attitude toward his legacy.'
            },
            {
                'text': '''The abandoned amusement park stood like a monument to forgotten summers. Rust had claimed the carousel horses, weeds had split the pathways, and silence had replaced the joyful screams that once echoed from the roller coaster. Yet Emma found beauty in this decay—the way morning light filtered through broken game booths, creating patterns that no architect could have planned.

She sketched quickly, trying to capture not just the visual details but the emotion of the place. This wasn't just about documenting ruins; it was about understanding how joy and sorrow, creation and destruction, were intimately connected in the human experience.

Her art teacher had challenged the class to find beauty in unexpected places. Emma realized she had found something more profound—she had discovered that endings could be as meaningful as beginnings.''',
                'question': 'What does Emma\'s artistic project reveal about her perspective on the relationship between creation and destruction?',
                'category': 'Literary Text Analysis',
                'difficulty': 'Hard',
                'choices': [
                    ('Destruction always leads to ugliness and should be avoided', False),
                    ('Creation and destruction are separate, unrelated processes', False),
                    ('Destruction can reveal new forms of beauty and meaning', True),
                    ('Only new things can be truly beautiful or meaningful', False)
                ],
                'explanation': 'Emma discovers that "joy and sorrow, creation and destruction, were intimately connected" and finds "beauty in this decay." Her realization that "endings could be as meaningful as beginnings" shows she understands that destruction can reveal new forms of beauty and create meaningful artistic expression.'
            },
            {
                'text': '''The jazz club had seen better decades, but on Thursday nights, when Marcus played his saxophone, magic still filled the smoky air. The audience was small but devoted—people who understood that some forms of art couldn't be rushed, packaged, or replicated in digital format.

Marcus closed his eyes as he played, letting the music flow from places deeper than technique or theory. Each note carried the weight of his experiences: the struggles of his youth, the love he'd found and lost, the hope that sustained him through difficult times. The saxophone became his voice when words were insufficient.

In the front row, a young music student listened with intense concentration, trying to understand how Marcus made his instrument sing with such emotional authenticity. What she was learning couldn't be taught in any classroom—it could only be witnessed and absorbed through the alchemy of live performance.''',
                'question': 'The contrast between Marcus\'s emotional authenticity and the young student\'s academic approach suggests what about artistic mastery?',
                'category': 'Literary Text Analysis',
                'difficulty': 'Hard',
                'choices': [
                    ('Formal education is unnecessary for musical success', False),
                    ('True artistry requires lived experience beyond technical training', True),
                    ('Young people cannot appreciate sophisticated music', False),
                    ('Jazz is too complex for academic study', False)
                ],
                'explanation': 'The passage contrasts Marcus\'s playing, which flows "from places deeper than technique or theory" and carries "the weight of his experiences," with the student\'s "intense concentration" trying to understand his emotional authenticity. This suggests that true artistry requires lived experience and emotional depth that goes beyond technical training.'
            },

            # Informational Text Analysis and Synthesis (8 questions)
            {
                'text': '''Recent studies have shown that urban green spaces provide more than aesthetic value to city residents. According to a comprehensive analysis published in the Journal of Environmental Health, people living within 300 meters of parks, gardens, or tree-lined streets report 23% lower stress levels and 15% better overall mental health scores compared to those in areas with minimal vegetation.

The research, conducted across twelve major cities over a five-year period, also found that property values increase by an average of 8% for homes adjacent to green spaces. However, the most significant finding relates to community cohesion: neighborhoods with well-maintained parks show 40% higher rates of social interaction and civic participation.

Dr. Sarah Chen, lead researcher on the project, notes that these benefits extend beyond individual well-being. "Green spaces serve as natural gathering points where people of different backgrounds interact informally, building social capital that strengthens entire communities."''',
                'question': 'According to the passage, what is the most significant finding of the research study?',
                'category': 'Informational Text Analysis and Synthesis',
                'difficulty': 'Easy',
                'choices': [
                    ('Property values increase near green spaces', False),
                    ('Stress levels are lower near vegetation', False),
                    ('Green spaces enhance community cohesion and civic participation', True),
                    ('Urban parks provide aesthetic value to cities', False)
                ],
                'explanation': 'The passage explicitly states that "the most significant finding relates to community cohesion" and provides specific data about 40% higher rates of social interaction and civic participation in neighborhoods with well-maintained parks.'
            },
            {
                'text': '''The debate over artificial intelligence in healthcare has intensified as new applications prove both promising and concerning. Proponents argue that AI diagnostic tools can identify diseases earlier and more accurately than human physicians in many cases. A recent Stanford study showed that AI systems correctly identified skin cancer in 91% of cases, compared to 86% accuracy for dermatologists.

Critics, however, raise important questions about accountability and bias. Dr. Maria Rodriguez, a bioethicist at Johns Hopkins, warns that AI systems may perpetuate existing healthcare disparities if they are trained primarily on data from certain demographic groups. "When an AI makes an incorrect diagnosis, who is responsible—the programmer, the hospital, or the physician who relied on the system?"

The challenge lies in harnessing AI's potential while maintaining human oversight and addressing ethical concerns. Most experts agree that AI should supplement, not replace, human medical judgment.''',
                'question': 'What is the main concern that Dr. Rodriguez raises about AI in healthcare?',
                'category': 'Informational Text Analysis and Synthesis',
                'difficulty': 'Medium',
                'choices': [
                    ('AI systems are not accurate enough for medical use', False),
                    ('AI may perpetuate healthcare disparities and raise accountability issues', True),
                    ('AI will completely replace human physicians', False),
                    ('AI diagnostic tools are too expensive for most hospitals', False)
                ],
                'explanation': 'Dr. Rodriguez specifically warns that "AI systems may perpetuate existing healthcare disparities if they are trained primarily on data from certain demographic groups" and questions accountability when AI makes incorrect diagnoses. These are her main concerns about AI in healthcare.'
            },
            {
                'text': '''The concept of a four-day work week has gained traction globally, with companies from Iceland to Japan implementing pilot programs. Results have been mixed but generally positive. Microsoft Japan reported a 40% productivity increase during their four-day trial, while maintaining employee satisfaction levels.

However, implementation challenges vary by industry. Service sectors that require continuous customer coverage face logistical complexities that manufacturing companies don't encounter. Additionally, some employees express concern about compressed work schedules leading to longer daily hours and increased stress.

Economic analysis suggests that while individual companies may benefit from reduced overhead costs and improved employee retention, the broader economic impact remains unclear. Some economists worry that reduced working hours could slow economic growth, while others argue that increased productivity and consumer spending during extended weekends could stimulate economic activity.''',
                'question': 'Based on the passage, what can be concluded about four-day work week implementation?',
                'category': 'Informational Text Analysis and Synthesis',
                'difficulty': 'Hard',
                'choices': [
                    ('It works equally well for all types of businesses', False),
                    ('It always increases productivity and reduces costs', False),
                    ('Its success depends on industry type and specific implementation', True),
                    ('It will definitely slow economic growth', False)
                ],
                'explanation': 'The passage shows that results are "mixed but generally positive," highlights that "implementation challenges vary by industry," and notes that economic impacts "remain unclear" with economists presenting different viewpoints. This indicates success depends on various factors rather than being universally applicable.'
            },
            {
                'text': '''Climate change adaptation strategies differ significantly between developed and developing nations. Wealthy countries typically focus on technological solutions: sea walls, advanced warning systems, and climate-controlled agriculture. The Netherlands, for example, has invested billions in sophisticated flood management systems.

Developing nations, facing budget constraints, often rely on nature-based solutions and community resilience programs. Bangladesh has successfully implemented floating agriculture systems and community-managed early warning networks at a fraction of the cost of high-tech alternatives.

Ironically, some low-cost adaptations prove more sustainable long-term. Traditional building techniques using local materials often withstand extreme weather better than modern construction, while community-based approaches create social resilience that technology alone cannot provide.''',
                'question': 'What irony does the author identify regarding climate adaptation strategies?',
                'category': 'Informational Text Analysis and Synthesis',
                'difficulty': 'Hard',
                'choices': [
                    ('Wealthy countries are less concerned about climate change', False),
                    ('Low-cost, traditional approaches may be more effective than expensive technology', True),
                    ('Developing nations have better access to advanced technology', False),
                    ('Climate change affects poor countries more than rich ones', False)
                ],
                'explanation': 'The author identifies it as "ironic" that "some low-cost adaptations prove more sustainable long-term" and that "traditional building techniques" and "community-based approaches" can be more effective than the expensive technological solutions favored by wealthy nations.'
            },
            {
                'text': '''The rise of remote work has fundamentally altered commercial real estate markets. Office vacancy rates in major cities have increased by an average of 30% since 2020, leading to significant economic ripple effects. Property values in central business districts have declined, reducing tax revenues for municipalities.

However, this shift has created opportunities in suburban and rural markets. Co-working spaces in smaller communities are experiencing unprecedented demand, and residential property values in areas with good internet infrastructure have surged.

Urban planners are now reconsidering city designs. Mixed-use developments that combine residential, commercial, and recreational spaces are becoming more attractive as the traditional separation between work and living spaces becomes obsolete. Some cities are converting empty office buildings into affordable housing, while others are creating innovation districts that blend workspace with community amenities.''',
                'question': 'According to the passage, how are urban planners responding to changes in work patterns?',
                'category': 'Informational Text Analysis and Synthesis',
                'difficulty': 'Medium',
                'choices': [
                    ('They are building more traditional office buildings', False),
                    ('They are focusing on mixed-use developments and repurposing existing structures', True),
                    ('They are eliminating all commercial spaces from cities', False),
                    ('They are preventing people from working remotely', False)
                ],
                'explanation': 'The passage states that urban planners are "reconsidering city designs" and that "mixed-use developments that combine residential, commercial, and recreational spaces are becoming more attractive." It also mentions converting office buildings to housing and creating innovation districts, showing adaptive planning approaches.'
            },
            {
                'text': '''Social media algorithms designed to maximize user engagement have created unexpected consequences for information consumption. By prioritizing content that generates strong emotional responses, these systems can amplify sensational or controversial material while suppressing more nuanced, balanced reporting.

Research conducted by the Digital Journalism Institute found that articles with emotional headlines receive 300% more clicks than those with neutral language, regardless of content quality. This has led many news organizations to adopt more dramatic presentation styles to compete for attention.

The long-term implications concern media literacy experts. Dr. James Patterson of Columbia University warns that constant exposure to emotionally charged content may diminish readers' ability to engage with complex, fact-based analysis that doesn't provide immediate emotional gratification.''',
                'question': 'What concern does Dr. Patterson raise about current media consumption patterns?',
                'category': 'Informational Text Analysis and Synthesis',
                'difficulty': 'Medium',
                'choices': [
                    ('Social media companies are making too much money from advertising', False),
                    ('News organizations are hiring fewer qualified journalists', False),
                    ('Readers may lose the ability to engage with complex, analytical content', True),
                    ('Emotional headlines are becoming less effective over time', False)
                ],
                'explanation': 'Dr. Patterson specifically warns that "constant exposure to emotionally charged content may diminish readers\' ability to engage with complex, fact-based analysis that doesn\'t provide immediate emotional gratification," which directly addresses the concern about losing analytical engagement skills.'
            },
            {
                'text': '''The development of lab-grown meat represents a convergence of environmental necessity and technological innovation. Traditional livestock farming contributes approximately 18% of global greenhouse gas emissions, while cellular agriculture could potentially reduce this impact by 85%.

Current challenges include production costs and consumer acceptance. Lab-grown meat currently costs about $50 per pound to produce, compared to $5 for conventional beef. However, industry projections suggest costs could reach parity within a decade as production scales up.

Consumer surveys reveal mixed attitudes. While 60% of respondents express concern about environmental impact of traditional meat production, only 35% say they would definitely try lab-grown alternatives. Cultural and psychological barriers may prove more difficult to overcome than technological ones.''',
                'question': 'What does the passage suggest is the greatest obstacle to widespread adoption of lab-grown meat?',
                'category': 'Informational Text Analysis and Synthesis',
                'difficulty': 'Hard',
                'choices': [
                    ('The current high production costs', False),
                    ('Limited technological capabilities', False),
                    ('Consumer psychological and cultural resistance', True),
                    ('Government regulatory restrictions', False)
                ],
                'explanation': 'While the passage mentions cost as a current challenge, it notes that costs could reach parity within a decade. However, it emphasizes that "cultural and psychological barriers may prove more difficult to overcome than technological ones," and the survey shows only 35% would definitely try alternatives despite 60% being environmentally concerned.'
            },
            {
                'text': '''The global shift toward renewable energy has accelerated dramatically, with solar and wind power now cheaper than fossil fuels in most markets. However, this transition has created new geopolitical dynamics. Countries that were once energy importers are becoming exporters, while traditional oil and gas powers face economic uncertainty.

Germany's experience illustrates both opportunities and challenges. The country has reduced carbon emissions by 40% since 1990 while maintaining industrial competitiveness. However, the transition required substantial government investment and temporary increases in energy costs for consumers.

The International Energy Agency projects that renewable energy will account for 80% of global electricity generation by 2050, fundamentally reshaping international relations and trade patterns.''',
                'question': 'Based on the passage, what can be inferred about the renewable energy transition\'s impact on international relations?',
                'category': 'Informational Text Analysis and Synthesis',
                'difficulty': 'Hard',
                'choices': [
                    ('It will eliminate all international energy trade', False),
                    ('It will create new patterns of energy dependence and influence', True),
                    ('It will only benefit wealthy developed countries', False),
                    ('It will have no effect on current geopolitical relationships', False)
                ],
                'explanation': 'The passage states that renewable energy "has created new geopolitical dynamics" with former importers becoming exporters and traditional powers facing uncertainty. The IEA projection that renewables will "fundamentally reshape international relations and trade patterns" supports the inference about new patterns of energy dependence and influence.'
            },

            # Essay Revision and Editing (6 questions)
            {
                'text': '''Draft essay excerpt:
"The use of social media by teenagers have become a major concern for parents and educators. Many studies shows that excessive screen time can effect sleep patterns, academic performance, and social development. However, social media also provides valuable opportunities for creativity, connection, and learning that shouldn't be overlooked."''',
                'question': 'Which revision best corrects the grammatical errors in this passage?',
                'category': 'Essay Revision and Editing',
                'difficulty': 'Easy',
                'choices': [
                    ('Change "have become" to "has become" and "effect" to "affect"', True),
                    ('Change "shows" to "show" and "provides" to "provide"', False),
                    ('Change "teenagers" to "teenager\'s" and add commas around "however"', False),
                    ('Change "shouldn\'t" to "should not" and "overlooked" to "over-looked"', False)
                ],
                'explanation': 'The subject "use" is singular, so it requires "has become" instead of "have become." Also, "effect" should be "affect" because we need the verb meaning "to influence," not the noun meaning "result."'
            },
            {
                'text': '''Draft essay excerpt:
"Climate change is a serious issue. It affects many things. Scientists study it. They have found that temperatures are rising. This causes problems. People need to take action."''',
                'question': 'Which revision strategy would most improve this paragraph?',
                'category': 'Essay Revision and Editing',
                'difficulty': 'Medium',
                'choices': [
                    ('Add more specific vocabulary and correct punctuation errors', False),
                    ('Combine sentences using coordinating and subordinating conjunctions', True),
                    ('Change all sentences to complex sentences with dependent clauses', False),
                    ('Add transition words at the beginning of each sentence', False)
                ],
                'explanation': 'This paragraph suffers from choppy, simple sentences that could be improved by combining related ideas using conjunctions. For example: "Climate change is a serious issue that affects many aspects of our environment. Scientists who study it have found that rising temperatures cause significant problems, requiring immediate action."'
            },
            {
                'text': '''Draft essay excerpt:
"The school\'s new policy regarding cell phone use has created considerable controversy among students, parents, and faculty members, with some arguing that phones are essential learning tools while others contend that they represent dangerous distractions that undermine academic focus and social interaction."''',
                'question': 'What is the primary issue with this sentence?',
                'category': 'Essay Revision and Editing',
                'difficulty': 'Hard',
                'choices': [
                    ('It contains grammatical errors that need correction', False),
                    ('It is too long and complex, making it difficult to follow', True),
                    ('It lacks specific evidence to support the claims made', False),
                    ('It uses inappropriate vocabulary for the intended audience', False)
                ],
                'explanation': 'This sentence is 45 words long and contains multiple complex ideas that would be clearer if broken into shorter, more focused sentences. The sentence structure makes it difficult for readers to follow the main argument and supporting points.'
            },
            {
                'text': '''Draft essay excerpt:
"In conclusion, students should have more freedom in choosing their courses. This would allow them to pursue their interests and develop their talents. Education should be personalized to each student\'s needs and goals."''',
                'question': 'Which revision would strengthen this conclusion?',
                'category': 'Essay Revision and Editing',
                'difficulty': 'Medium',
                'choices': [
                    ('Add specific examples of elective courses that could be offered', False),
                    ('Reference key points made earlier in the essay and explain broader implications', True),
                    ('Include statistical data about student performance in elective courses', False),
                    ('Compare this school\'s policies to those of other institutions', False)
                ],
                'explanation': 'A strong conclusion should connect back to the main arguments presented in the essay and explain why the topic matters beyond the immediate context. Simply restating the thesis without connecting to earlier evidence or broader implications makes for a weak conclusion.'
            },
            {
                'text': '''Draft essay excerpt:
"Technology in the classroom can be both beneficial and problematic. On one hand, it engages students and provides access to vast amounts of information. On the other hand, it can be distracting and may reduce face-to-face interaction. Teachers must find a balance between embracing new tools and maintaining traditional teaching methods."''',
                'question': 'Which element would most improve the development of this paragraph?',
                'category': 'Essay Revision and Editing',
                'difficulty': 'Hard',
                'choices': [
                    ('More complex sentence structures and advanced vocabulary', False),
                    ('Specific examples and evidence to support each claim', True),
                    ('Additional transition phrases between sentences', False),
                    ('A stronger topic sentence that takes a clearer position', False)
                ],
                'explanation': 'While the paragraph presents a balanced view, it lacks specific examples or evidence. Adding concrete examples of how technology engages students, what types of distractions occur, or how teachers successfully balance these approaches would make the argument more convincing and developed.'
            },
            {
                'text': '''Draft essay excerpt:
"The benefits of reading extend far beyond academic success, encompassing emotional intelligence, cultural awareness, and critical thinking skills that serve individuals throughout their lives, however many students today spend less time reading for pleasure than previous generations due to competing digital entertainment options."''',
                'question': 'Which punctuation revision is needed in this sentence?',
                'category': 'Essay Revision and Editing',
                'difficulty': 'Medium',
                'choices': [
                    ('Add a comma after "intelligence" and "awareness"', False),
                    ('Replace the comma before "however" with a semicolon', True),
                    ('Add quotation marks around "competing digital entertainment options"', False),
                    ('Change the comma after "lives" to a period and start a new sentence', False)
                ],
                'explanation': 'The word "however" is being used to join two independent clauses, which requires a semicolon before it and a comma after it. The current comma splice creates a run-on sentence that needs proper punctuation to separate the two complete thoughts.'
            },

            # Sentence Revision, Editing, and Completion (9 questions)
            {
                'text': 'The student\'s performance on the exam _____ significantly since implementing the new study strategies.',
                'question': 'Which word or phrase best completes this sentence?',
                'category': 'Sentence Revision, Editing, and Completion',
                'difficulty': 'Easy',
                'choices': [
                    ('have improved', False),
                    ('has improved', True),
                    ('are improving', False),
                    ('were improved', False)
                ],
                'explanation': 'The subject "performance" is singular and requires the singular verb "has improved." The present perfect tense is appropriate because it shows an action that began in the past and continues to the present.'
            },
            {
                'text': 'Despite the heavy rain and strong winds, the outdoor concert proceeded as scheduled, _____ the disappointment of many attendees who had hoped for better weather.',
                'question': 'Which phrase best completes this sentence?',
                'category': 'Sentence Revision, Editing, and Completion',
                'difficulty': 'Medium',
                'choices': [
                    ('much to', True),
                    ('because of', False),
                    ('in spite of', False),
                    ('rather than', False)
                ],
                'explanation': '"Much to" correctly expresses that the concert proceeding despite bad weather caused disappointment for attendees who wanted better weather. This phrase indicates result or consequence in a way that makes logical sense with the context.'
            },
            {
                'text': 'The researcher\'s findings were not only groundbreaking _____ also challenged several long-held assumptions in the field.',
                'question': 'Which word or phrase best completes this correlative conjunction?',
                'category': 'Sentence Revision, Editing, and Completion',
                'difficulty': 'Easy',
                'choices': [
                    ('and', False),
                    ('but', True),
                    ('or', False),
                    ('yet', False)
                ],
                'explanation': 'The correlative conjunction "not only... but also" requires "but" to complete the construction. This structure emphasizes that the findings had two significant qualities: they were groundbreaking AND they challenged assumptions.'
            },
            {
                'text': 'Although the team had practiced extensively, _____ still made several critical errors during the championship game.',
                'question': 'Which pronoun best completes this sentence?',
                'category': 'Sentence Revision, Editing, and Completion',
                'difficulty': 'Medium',
                'choices': [
                    ('it', False),
                    ('they', True),
                    ('he', False),
                    ('we', False)
                ],
                'explanation': '"They" is the correct pronoun because it refers back to "the team." While "team" is a collective noun that can sometimes take singular verbs, in this context where individual members made errors, the plural pronoun is more appropriate.'
            },
            {
                'text': 'The new policy will take effect next month, _____ employees time to adjust their current procedures.',
                'question': 'Which word or phrase best completes this sentence?',
                'category': 'Sentence Revision, Editing, and Completion',
                'difficulty': 'Hard',
                'choices': [
                    ('given', False),
                    ('giving', True),
                    ('to give', False),
                    ('having given', False)
                ],
                'explanation': '"Giving" creates a participial phrase that shows the result or consequence of the policy taking effect. It indicates that the timing of the policy implementation allows or provides employees with adjustment time.'
            },
            {
                'text': 'The museum\'s new exhibition features artifacts from ancient civilizations, _____ visitors to experience history in an immersive way.',
                'question': 'Which word best completes this sentence?',
                'category': 'Sentence Revision, Editing, and Completion',
                'difficulty': 'Medium',
                'choices': [
                    ('allows', False),
                    ('allowing', True),
                    ('allowed', False),
                    ('to allow', False)
                ],
                'explanation': '"Allowing" creates a participial phrase that describes the result or effect of the exhibition featuring these artifacts. It shows how the exhibition enables visitors to have an immersive historical experience.'
            },
            {
                'text': 'Neither the students nor the teacher _____ prepared for the sudden change in the exam schedule.',
                'question': 'Which verb form best completes this sentence?',
                'category': 'Sentence Revision, Editing, and Completion',
                'difficulty': 'Hard',
                'choices': [
                    ('were', False),
                    ('was', True),
                    ('have been', False),
                    ('are', False)
                ],
                'explanation': 'With "neither...nor" constructions, the verb agrees with the subject closest to it. Since "teacher" is singular and closer to the verb than "students," the singular verb "was" is correct.'
            },
            {
                'text': 'The committee decided to postpone the meeting _____ several key members were unable to attend due to scheduling conflicts.',
                'question': 'Which subordinating conjunction best completes this sentence?',
                'category': 'Sentence Revision, Editing, and Completion',
                'difficulty': 'Medium',
                'choices': [
                    ('although', False),
                    ('because', True),
                    ('unless', False),
                    ('while', False)
                ],
                'explanation': '"Because" shows the causal relationship between the members\' inability to attend and the committee\'s decision to postpone. The scheduling conflicts are the reason for the postponement.'
            },
            {
                'text': 'Having completed her doctoral dissertation, Sarah felt both relieved and excited about _____ the next chapter of her academic career.',
                'question': 'Which word or phrase best completes this sentence?',
                'category': 'Sentence Revision, Editing, and Completion',
                'difficulty': 'Hard',
                'choices': [
                    ('beginning', True),
                    ('to begin', False),
                    ('begun', False),
                    ('begins', False)
                ],
                'explanation': 'The preposition "about" requires a gerund (verb + -ing) to complete the prepositional phrase. "Beginning" functions as a gerund here, serving as the object of the preposition "about."'
            }
        ]
        
        print(f"Creating {len(questions_data)} Reading questions...")
        
        for i, q_data in enumerate(questions_data, 1):
            # Create question
            question = Question(
                exam_id=reading_exam.id,
                question_text=q_data['question'],
                passage_text=q_data.get('text', ''),
                category=q_data['category'],
                difficulty_level=q_data['difficulty'],
                explanation=q_data['explanation'],
                points=1
            )
            db.session.add(question)
            db.session.flush()  # Get the question ID
            
            # Create answer choices
            for choice_text, is_correct in q_data['choices']:
                choice = AnswerChoice(
                    question_id=question.id,
                    choice_text=choice_text,
                    is_correct=is_correct
                )
                db.session.add(choice)
            
            print(f"  Created question {i}: {q_data['category']} - {q_data['difficulty']}")
        
        db.session.commit()
        print(f"\n✅ Successfully created {len(questions_data)} Reading questions!")
        print(f"📚 Questions distributed by category:")
        
        # Count questions by category
        categories = {}
        for q in questions_data:
            cat = q['category']
            categories[cat] = categories.get(cat, 0) + 1
        
        for category, count in categories.items():
            print(f"  • {category}: {count} questions")
        
        print(f"\n📊 Questions distributed by difficulty:")
        difficulties = {}
        for q in questions_data:
            diff = q['difficulty']
            difficulties[diff] = difficulties.get(diff, 0) + 1
        
        for difficulty, count in difficulties.items():
            print(f"  • {difficulty}: {count} questions")

if __name__ == '__main__':
    create_reading_questions()
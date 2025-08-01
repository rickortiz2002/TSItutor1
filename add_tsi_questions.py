#!/usr/bin/env python3
"""
Add TSI-style Mathematics Questions to the FERPA Practice Exam Platform
Based on TSIA2 Mathematics Sample Questions covering four main categories:
1. Quantitative Reasoning
2. Algebraic Reasoning  
3. Geometric and Spatial Reasoning
4. Probabilistic and Statistical Reasoning
"""

import os
import sys
from datetime import datetime

# Add the project root to Python path
sys.path.insert(0, os.path.abspath('.'))

from app import create_app, db
from app.models import Tenant, Exam, Question, AnswerChoice

def create_tsi_mathematics_exam():
    """Create a comprehensive TSI Mathematics practice exam"""
    
    app = create_app()
    with app.app_context():
        # Get the demo tenant
        tenant = Tenant.query.filter_by(domain='demo.university.edu').first()
        if not tenant:
            print("Demo tenant not found!")
            return
        
        # Create TSI Mathematics Exam
        tsi_exam = Exam(
            name='TSI Mathematics Practice Exam',
            description='Comprehensive practice exam covering all four TSIA2 mathematics categories: Quantitative Reasoning, Algebraic Reasoning, Geometric and Spatial Reasoning, and Probabilistic and Statistical Reasoning.',
            subject='Mathematics',
            grade_level='College Readiness',
            duration_minutes=90,
            passing_score=70.0,
            is_active=True,
            is_practice=True,
            tenant_id=tenant.id
        )
        
        db.session.add(tsi_exam)
        db.session.flush()  # Get the exam ID
        
        # TSI Mathematics Questions
        questions_data = [
            # QUANTITATIVE REASONING QUESTIONS
            {
                'content': 'If there are 2.2 pounds in 1 kilogram, how many pounds are there in x kilograms?',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'easy',
                'tags': ['quantitative_reasoning', 'proportions', 'unit_conversion'],
                'choices': [
                    {'content': 'x/2.2', 'is_correct': False, 'explanation': 'This would give kilograms per pound, not pounds per kilogram.'},
                    {'content': '2.2x', 'is_correct': True, 'explanation': 'If 1 kilogram = 2.2 pounds, then x kilograms = 2.2x pounds.'},
                    {'content': '2.2 + x', 'is_correct': False, 'explanation': 'Addition is not the correct operation for unit conversion.'},
                    {'content': '2.2/x', 'is_correct': False, 'explanation': 'This would give an incorrect relationship.'}
                ]
            },
            {
                'content': 'Running at an average rate of 6 miles per hour, how many minutes would it take Kyle to run 3 miles?',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['quantitative_reasoning', 'rates', 'time_distance'],
                'choices': [
                    {'content': '18', 'is_correct': False, 'explanation': 'This is incorrect. Check your time conversion.'},
                    {'content': '30', 'is_correct': True, 'explanation': 'At 6 mph, it takes 1/2 hour to run 3 miles. 1/2 hour = 30 minutes.'},
                    {'content': '40', 'is_correct': False, 'explanation': 'This is too long for the given rate.'},
                    {'content': '45', 'is_correct': False, 'explanation': 'This is too long for the given rate.'}
                ]
            },
            {
                'content': 'If 7p - 4 = 8, what is the value of p?',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'easy',
                'tags': ['quantitative_reasoning', 'linear_equations', 'solving_equations'],
                'choices': [
                    {'content': '4/7', 'is_correct': False, 'explanation': 'Check your algebra steps carefully.'},
                    {'content': '7/12', 'is_correct': False, 'explanation': 'This is not correct. Add 4 to both sides first.'},
                    {'content': '12/7', 'is_correct': True, 'explanation': '7p - 4 = 8, so 7p = 12, therefore p = 12/7.'},
                    {'content': '7/4', 'is_correct': False, 'explanation': 'Check your algebraic manipulation.'}
                ]
            },
            {
                'content': 'Last year, a bakery sold w loaves of bread. This year, the bakery sold three more than twice the number of loaves sold last year. If next year the bakery plans on selling twice the number of loaves sold this year, how many loaves does the bakery expect to sell next year?',
                'type': 'multiple_choice',
                'points': 5,
                'difficulty': 'medium',
                'tags': ['quantitative_reasoning', 'algebraic_expressions', 'word_problems'],
                'choices': [
                    {'content': '2w', 'is_correct': False, 'explanation': 'This only accounts for twice last year, not the complete calculation.'},
                    {'content': '2w + 3', 'is_correct': False, 'explanation': 'This is what they sold this year, not next year.'},
                    {'content': '4w + 3', 'is_correct': False, 'explanation': 'This is missing a step in the calculation.'},
                    {'content': '4w + 6', 'is_correct': True, 'explanation': 'This year: 2w + 3. Next year: 2(2w + 3) = 4w + 6.'}
                ]
            },
            
            # ALGEBRAIC REASONING QUESTIONS
            {
                'content': 'If 5c - 2 = 3c, then 24c =',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['algebraic_reasoning', 'solving_equations', 'substitution'],
                'choices': [
                    {'content': '6', 'is_correct': False, 'explanation': 'Solve for c first, then multiply by 24.'},
                    {'content': '8', 'is_correct': False, 'explanation': 'Check your solution for c.'},
                    {'content': '16', 'is_correct': False, 'explanation': 'This is not the correct value.'},
                    {'content': '24', 'is_correct': True, 'explanation': '5c - 2 = 3c gives 2c = 2, so c = 1. Therefore 24c = 24(1) = 24.'}
                ]
            },
            {
                'content': 'In the xy-plane, the slope of the line y = mx - 4 is less than the slope of the line y = x - 4. Which of the following must be true about m?',
                'type': 'multiple_choice',
                'points': 5,
                'difficulty': 'medium',
                'tags': ['algebraic_reasoning', 'linear_functions', 'slope'],
                'choices': [
                    {'content': 'm = -1', 'is_correct': False, 'explanation': 'This is only one possible value, not the complete answer.'},
                    {'content': 'm = 1', 'is_correct': False, 'explanation': 'If m = 1, the slopes would be equal, not less than.'},
                    {'content': 'm < 1', 'is_correct': True, 'explanation': 'The slope of y = mx - 4 is m, and the slope of y = x - 4 is 1. Since m < 1, this is correct.'},
                    {'content': 'm > 1', 'is_correct': False, 'explanation': 'This would make the slope greater than, not less than.'}
                ]
            },
            {
                'content': 'Which of the following is NOT equivalent to (3x - 12)(x + 4)?',
                'type': 'multiple_choice',
                'points': 5,
                'difficulty': 'hard',
                'tags': ['algebraic_reasoning', 'factoring', 'polynomial_multiplication'],
                'choices': [
                    {'content': '3(x² - 8x + 16)', 'is_correct': True, 'explanation': 'This equals 3(x - 4)², which is different from the original expression.'},
                    {'content': '3(x² - 16)', 'is_correct': False, 'explanation': 'This can be factored as 3(x - 4)(x + 4), which equals (3x - 12)(x + 4).'},
                    {'content': '3x² - 48', 'is_correct': False, 'explanation': 'This is equivalent to 3(x² - 16) = 3(x - 4)(x + 4).'},
                    {'content': '3x(x + 4) - 12(x + 4)', 'is_correct': False, 'explanation': 'This factors to (3x - 12)(x + 4) by the distributive property.'}
                ]
            },
            {
                'content': 'If n is the least of two consecutive odd integers, which of the following represents the sum of the two integers?',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['algebraic_reasoning', 'consecutive_integers', 'expressions'],
                'choices': [
                    {'content': 'n + 1', 'is_correct': False, 'explanation': 'This would be for consecutive integers, not consecutive odd integers.'},
                    {'content': 'n + 2', 'is_correct': False, 'explanation': 'This is just the second integer, not the sum.'},
                    {'content': '2n + 1', 'is_correct': False, 'explanation': 'Check the sum of n and (n + 2).'},
                    {'content': '2n + 2', 'is_correct': True, 'explanation': 'The two consecutive odd integers are n and n + 2. Their sum is n + (n + 2) = 2n + 2.'}
                ]
            },
            
            # GEOMETRIC AND SPATIAL REASONING QUESTIONS
            {
                'content': 'The formula for the volume of a right circular cylinder is V = πr²h. If r = 2b and h = 5b + 3, what is the volume of the cylinder in terms of b?',
                'type': 'multiple_choice',
                'points': 5,
                'difficulty': 'medium',
                'tags': ['geometric_reasoning', 'volume', 'substitution'],
                'choices': [
                    {'content': '10πb² + 6πb', 'is_correct': False, 'explanation': 'Check your substitution of r = 2b into the formula.'},
                    {'content': '20πb³ + 12πb²', 'is_correct': True, 'explanation': 'V = π(2b)²(5b + 3) = 4πb²(5b + 3) = 20πb³ + 12πb².'},
                    {'content': '20π²b³ + 12π²b²', 'is_correct': False, 'explanation': 'You have an extra π in your calculation.'},
                    {'content': '50πb³ + 20πb² + 90πb', 'is_correct': False, 'explanation': 'This appears to be an error in expanding the expression.'}
                ]
            },
            {
                'content': 'If the cost of carpeting a floor is $2.50 per square foot, how much will it cost to carpet a rectangular floor that is 10 feet by 12 feet?',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'easy',
                'tags': ['geometric_reasoning', 'area', 'rectangles', 'cost_calculation'],
                'choices': [
                    {'content': '$112.00', 'is_correct': False, 'explanation': 'Check your area calculation.'},
                    {'content': '$120.00', 'is_correct': False, 'explanation': 'This is the area, not the cost.'},
                    {'content': '$250.00', 'is_correct': False, 'explanation': 'This is not the correct cost calculation.'},
                    {'content': '$300.00', 'is_correct': True, 'explanation': 'Area = 10 × 12 = 120 sq ft. Cost = 120 × $2.50 = $300.00.'}
                ]
            },
            {
                'content': 'The area of a triangle with base x and height (x + 1) is 21. What is the value of x?',
                'type': 'multiple_choice',
                'points': 5,
                'difficulty': 'medium',
                'tags': ['geometric_reasoning', 'triangles', 'area', 'quadratic_equations'],
                'choices': [
                    {'content': '3', 'is_correct': False, 'explanation': 'Check your quadratic equation solution.'},
                    {'content': '6', 'is_correct': True, 'explanation': 'Area = ½×base×height = ½×x×(x+1) = 21. So x(x+1) = 42, giving x² + x - 42 = 0. Solving: x = 6.'},
                    {'content': '7', 'is_correct': False, 'explanation': 'This would give an area greater than 21.'},
                    {'content': '11', 'is_correct': False, 'explanation': 'This would give an area much greater than 21.'}
                ]
            },
            
            # PROBABILISTIC AND STATISTICAL REASONING QUESTIONS
            {
                'content': 'A history class is made up of 12 tenth graders and 9 eleventh graders. The tenth graders averaged 77 on the midterm exam, and the eleventh graders averaged 91 on the midterm exam. What was the average grade on the midterm exam for the entire class?',
                'type': 'multiple_choice',
                'points': 5,
                'difficulty': 'medium',
                'tags': ['statistical_reasoning', 'weighted_average', 'mean'],
                'choices': [
                    {'content': '82', 'is_correct': False, 'explanation': 'This is not the correct weighted average.'},
                    {'content': '83', 'is_correct': True, 'explanation': 'Total points: (12×77) + (9×91) = 924 + 819 = 1743. Average: 1743 ÷ 21 = 83.'},
                    {'content': '84', 'is_correct': False, 'explanation': 'Check your weighted average calculation.'},
                    {'content': '85', 'is_correct': False, 'explanation': 'This is too high for the given data.'}
                ]
            },
            {
                'content': 'Reyna has 5 coins worth 10 cents each and 4 coins worth 25 cents each. If she chooses two of these coins at random, what is the probability that the two coins combined will be worth at least 35 cents?',
                'type': 'multiple_choice',
                'points': 6,
                'difficulty': 'hard',
                'tags': ['probabilistic_reasoning', 'probability', 'combinations'],
                'choices': [
                    {'content': '5/18', 'is_correct': False, 'explanation': 'This is the probability that both coins are 10 cents.'},
                    {'content': '5/9', 'is_correct': False, 'explanation': 'Check your probability calculation.'},
                    {'content': '13/18', 'is_correct': True, 'explanation': 'P(at least 35¢) = 1 - P(both 10¢) = 1 - (5/9 × 4/8) = 1 - 5/18 = 13/18.'},
                    {'content': '71/72', 'is_correct': False, 'explanation': 'This probability is too high.'}
                ]
            },
            {
                'content': 'A dot plot shows that among 20 families in an apartment building, 8 families have 0 pets, 5 families have 1 pet, 4 families have 2 pets, 2 families have 3 pets, and 1 family has 4 pets. What fraction of the families have more than two pets?',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['statistical_reasoning', 'data_interpretation', 'fractions'],
                'choices': [
                    {'content': '3/20', 'is_correct': False, 'explanation': 'This only counts families with 3 pets.'},
                    {'content': '1/5', 'is_correct': True, 'explanation': 'Families with more than 2 pets: 2 + 1 = 3 families. Fraction: 3/20 = 1/5.'},
                    {'content': '1/4', 'is_correct': False, 'explanation': 'Check how many families have more than 2 pets.'},
                    {'content': '9/20', 'is_correct': False, 'explanation': 'This is counting the wrong families.'}
                ]
            },
            
            # ADDITIONAL CHALLENGING QUESTIONS
            {
                'content': 'Under ideal conditions, the population of a certain species doubles every nine years. If the population started with 100 individuals, which expression gives the population t years after the start?',
                'type': 'multiple_choice',
                'points': 6,
                'difficulty': 'hard',
                'tags': ['algebraic_reasoning', 'exponential_functions', 'population_growth'],
                'choices': [
                    {'content': '2 × 100^(9t)', 'is_correct': False, 'explanation': 'The base and exponent are incorrectly arranged.'},
                    {'content': '2 × 100^(t/9)', 'is_correct': False, 'explanation': 'The multiplier and base are switched.'},
                    {'content': '100 × 2^(9t)', 'is_correct': False, 'explanation': 'The exponent should be t/9, not 9t.'},
                    {'content': '100 × 2^(t/9)', 'is_correct': True, 'explanation': 'Since population doubles every 9 years, after t years it becomes 100 × 2^(t/9).'}
                ]
            },
            {
                'content': 'For which of the following values of x is the function f(x) = √(4 - x²) NOT defined as a real number?',
                'type': 'multiple_choice',
                'points': 5,
                'difficulty': 'medium',
                'tags': ['algebraic_reasoning', 'functions', 'domain', 'square_roots'],
                'choices': [
                    {'content': '-2', 'is_correct': False, 'explanation': 'f(-2) = √(4 - 4) = √0 = 0, which is defined.'},
                    {'content': '0', 'is_correct': False, 'explanation': 'f(0) = √(4 - 0) = √4 = 2, which is defined.'},
                    {'content': '2', 'is_correct': False, 'explanation': 'f(2) = √(4 - 4) = √0 = 0, which is defined.'},
                    {'content': '4', 'is_correct': True, 'explanation': 'f(4) = √(4 - 16) = √(-12), which is not a real number.'}
                ]
            },
            {
                'content': 'Richard bought 3 slices of cheese pizza and 2 sodas for $8.75. Jordan bought 2 slices of cheese pizza and 4 sodas for $8.50. How much would an order of 1 slice of cheese pizza and 3 sodas cost?',
                'type': 'multiple_choice',
                'points': 6,
                'difficulty': 'hard',
                'tags': ['algebraic_reasoning', 'systems_of_equations', 'word_problems'],
                'choices': [
                    {'content': '$3.25', 'is_correct': False, 'explanation': 'Check your system of equations solution.'},
                    {'content': '$5.25', 'is_correct': True, 'explanation': 'Solving the system: pizza = $2.25, soda = $1.00. So 1 pizza + 3 sodas = $2.25 + $3.00 = $5.25.'},
                    {'content': '$7.75', 'is_correct': False, 'explanation': 'This is too high based on the given prices.'},
                    {'content': '$17.25', 'is_correct': False, 'explanation': 'This is far too high.'}
                ]
            }
        ]
        
        # Add questions to the exam
        for i, q_data in enumerate(questions_data):
            question = Question(
                exam_id=tsi_exam.id,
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
        print(f"✅ Created TSI Mathematics Practice Exam with {len(questions_data)} questions")
        print(f"📊 Total Points: {total_points}")
        print(f"🎯 Categories Covered:")
        print("   • Quantitative Reasoning (ratios, proportions, linear equations)")
        print("   • Algebraic Reasoning (equations, functions, polynomials)")
        print("   • Geometric and Spatial Reasoning (area, volume, geometry)")
        print("   • Probabilistic and Statistical Reasoning (data, probability)")

if __name__ == '__main__':
    create_tsi_mathematics_exam()
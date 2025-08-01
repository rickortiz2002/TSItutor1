#!/usr/bin/env python3
"""
Create Comprehensive Math Question Bank (35 Questions)
Covering all TSIA2 Mathematics categories with varied difficulty levels
"""

import os
import sys
from datetime import datetime

# Add the project root to Python path
sys.path.insert(0, os.path.abspath('.'))

from app import create_app, db
from app.models import Tenant, Exam, Question, AnswerChoice

def create_comprehensive_math_bank():
    """Create a comprehensive 35-question TSI Math exam"""
    
    app = create_app()
    with app.app_context():
        # Get the demo tenant
        tenant = Tenant.query.filter_by(domain='demo.university.edu').first()
        if not tenant:
            print("Demo tenant not found!")
            return
        
        # Remove existing TSI Math exam
        existing_exam = Exam.query.filter_by(name='TSI Mathematics Practice Exam', tenant_id=tenant.id).first()
        if existing_exam:
            db.session.delete(existing_exam)
            db.session.commit()
        
        # Create new comprehensive TSI Mathematics Exam
        math_exam = Exam(
            name='TSI Mathematics Comprehensive Practice',
            description='Complete 35-question practice exam covering all TSIA2 mathematics domains: Quantitative Reasoning, Algebraic Reasoning, Geometric and Spatial Reasoning, and Probabilistic and Statistical Reasoning.',
            subject='Mathematics',
            grade_level='College Readiness',
            duration_minutes=90,
            passing_score=70.0,
            is_active=True,
            is_practice=True,
            tenant_id=tenant.id
        )
        
        db.session.add(math_exam)
        db.session.flush()  # Get the exam ID
        
        # Comprehensive Math Questions (35 questions)
        questions_data = [
            # QUANTITATIVE REASONING (12 questions)
            {
                'content': 'If 3x + 7 = 22, what is the value of x?',
                'type': 'multiple_choice',
                'points': 3,
                'difficulty': 'easy',
                'tags': ['quantitative_reasoning', 'linear_equations', 'algebra'],
                'choices': [
                    {'content': '3', 'is_correct': False, 'explanation': 'Check your algebra: 3(3) + 7 = 16, not 22.'},
                    {'content': '5', 'is_correct': True, 'explanation': '3x + 7 = 22, so 3x = 15, therefore x = 5.'},
                    {'content': '7', 'is_correct': False, 'explanation': 'This would give 3(7) + 7 = 28, which is too large.'},
                    {'content': '15', 'is_correct': False, 'explanation': 'This is the value of 3x, not x.'}
                ]
            },
            {
                'content': 'A recipe calls for 2/3 cup of flour. If you want to make 1.5 times the recipe, how much flour do you need?',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['quantitative_reasoning', 'fractions', 'multiplication'],
                'choices': [
                    {'content': '1 cup', 'is_correct': True, 'explanation': '(2/3) × 1.5 = (2/3) × (3/2) = 1 cup.'},
                    {'content': '3/4 cup', 'is_correct': False, 'explanation': 'This is incorrect. Multiply 2/3 by 1.5.'},
                    {'content': '1 1/3 cups', 'is_correct': False, 'explanation': 'This is too much flour for the recipe.'},
                    {'content': '2/5 cup', 'is_correct': False, 'explanation': 'This is less than the original amount needed.'}
                ]
            },
            {
                'content': 'What is 15% of 240?',
                'type': 'multiple_choice',
                'points': 3,
                'difficulty': 'easy',
                'tags': ['quantitative_reasoning', 'percentages', 'calculation'],
                'choices': [
                    {'content': '24', 'is_correct': False, 'explanation': 'This is 10% of 240, not 15%.'},
                    {'content': '36', 'is_correct': True, 'explanation': '15% = 0.15, so 0.15 × 240 = 36.'},
                    {'content': '48', 'is_correct': False, 'explanation': 'This is 20% of 240.'},
                    {'content': '60', 'is_correct': False, 'explanation': 'This is 25% of 240.'}
                ]
            },
            {
                'content': 'If a car travels 180 miles in 3 hours, what is its average speed in miles per hour?',
                'type': 'multiple_choice',
                'points': 3,
                'difficulty': 'easy',
                'tags': ['quantitative_reasoning', 'rates', 'division'],
                'choices': [
                    {'content': '50 mph', 'is_correct': False, 'explanation': 'Check the division: 180 ÷ 3 ≠ 50.'},
                    {'content': '55 mph', 'is_correct': False, 'explanation': 'This is not the correct quotient.'},
                    {'content': '60 mph', 'is_correct': True, 'explanation': 'Speed = distance ÷ time = 180 ÷ 3 = 60 mph.'},
                    {'content': '65 mph', 'is_correct': False, 'explanation': 'This speed would cover more than 180 miles in 3 hours.'}
                ]
            },
            {
                'content': 'A store offers a 20% discount on a $85 item. What is the sale price?',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['quantitative_reasoning', 'percentages', 'discount'],
                'choices': [
                    {'content': '$65', 'is_correct': False, 'explanation': 'This is too low. The discount is $17, not $20.'},
                    {'content': '$68', 'is_correct': True, 'explanation': '20% of $85 = $17, so sale price = $85 - $17 = $68.'},
                    {'content': '$70', 'is_correct': False, 'explanation': 'This would be about an 18% discount.'},
                    {'content': '$75', 'is_correct': False, 'explanation': 'This is only about a 12% discount.'}
                ]
            },
            {
                'content': 'If 5 pounds of apples cost $7.50, how much would 8 pounds cost?',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['quantitative_reasoning', 'proportions', 'unit_rate'],
                'choices': [
                    {'content': '$10.50', 'is_correct': False, 'explanation': 'This is not the correct proportion.'},
                    {'content': '$12.00', 'is_correct': True, 'explanation': 'Unit rate: $7.50 ÷ 5 = $1.50 per pound. 8 × $1.50 = $12.00.'},
                    {'content': '$13.50', 'is_correct': False, 'explanation': 'This is too high for the given unit rate.'},
                    {'content': '$15.00', 'is_correct': False, 'explanation': 'This would be $15 total, which is too expensive.'}
                ]
            },
            {
                'content': 'Simplify: (3/4) ÷ (2/5)',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['quantitative_reasoning', 'fractions', 'division'],
                'choices': [
                    {'content': '6/20', 'is_correct': False, 'explanation': 'This would be the result of multiplication, not division.'},
                    {'content': '15/8', 'is_correct': True, 'explanation': '(3/4) ÷ (2/5) = (3/4) × (5/2) = 15/8.'},
                    {'content': '5/6', 'is_correct': False, 'explanation': 'This is not the correct result of the division.'},
                    {'content': '8/15', 'is_correct': False, 'explanation': 'This is the reciprocal of the correct answer.'}
                ]
            },
            {
                'content': 'A box contains 45 red marbles and 55 blue marbles. What percentage are red?',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['quantitative_reasoning', 'percentages', 'ratios'],
                'choices': [
                    {'content': '40%', 'is_correct': False, 'explanation': 'This is close but not exact.'},
                    {'content': '45%', 'is_correct': True, 'explanation': 'Total = 100 marbles. Red = 45/100 = 45%.'},
                    {'content': '50%', 'is_correct': False, 'explanation': 'This would be true if there were equal numbers of each color.'},
                    {'content': '55%', 'is_correct': False, 'explanation': 'This is the percentage of blue marbles.'}
                ]
            },
            {
                'content': 'If 2x - 5 = 11, what is the value of 4x + 1?',
                'type': 'multiple_choice',
                'points': 5,
                'difficulty': 'hard',
                'tags': ['quantitative_reasoning', 'linear_equations', 'substitution'],
                'choices': [
                    {'content': '25', 'is_correct': False, 'explanation': 'First solve for x, then substitute into 4x + 1.'},
                    {'content': '33', 'is_correct': True, 'explanation': '2x - 5 = 11 gives x = 8. So 4x + 1 = 4(8) + 1 = 33.'},
                    {'content': '35', 'is_correct': False, 'explanation': 'Check your value of x and recalculate.'},
                    {'content': '37', 'is_correct': False, 'explanation': 'This is not the correct result.'}
                ]
            },
            {
                'content': 'A swimming pool is being filled at a rate of 250 gallons per hour. How long will it take to fill a 3,000-gallon pool?',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['quantitative_reasoning', 'rates', 'time'],
                'choices': [
                    {'content': '10 hours', 'is_correct': False, 'explanation': 'This would only fill 2,500 gallons.'},
                    {'content': '12 hours', 'is_correct': True, 'explanation': 'Time = Volume ÷ Rate = 3,000 ÷ 250 = 12 hours.'},
                    {'content': '15 hours', 'is_correct': False, 'explanation': 'This would overfill the pool.'},
                    {'content': '20 hours', 'is_correct': False, 'explanation': 'This is much too long for the given rate.'}
                ]
            },
            {
                'content': 'Convert 0.375 to a fraction in lowest terms.',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['quantitative_reasoning', 'decimals', 'fractions'],
                'choices': [
                    {'content': '3/8', 'is_correct': True, 'explanation': '0.375 = 375/1000 = 3/8 when reduced to lowest terms.'},
                    {'content': '2/5', 'is_correct': False, 'explanation': '2/5 = 0.4, which is not equal to 0.375.'},
                    {'content': '5/8', 'is_correct': False, 'explanation': '5/8 = 0.625, which is larger than 0.375.'},
                    {'content': '1/3', 'is_correct': False, 'explanation': '1/3 ≈ 0.333, which is less than 0.375.'}
                ]
            },
            {
                'content': 'A recipe serves 6 people and calls for 4 cups of broth. How many cups of broth are needed to serve 15 people?',
                'type': 'multiple_choice',
                'points': 5,
                'difficulty': 'hard',
                'tags': ['quantitative_reasoning', 'proportions', 'scaling'],
                'choices': [
                    {'content': '8 cups', 'is_correct': False, 'explanation': 'This would only serve 12 people.'},
                    {'content': '10 cups', 'is_correct': True, 'explanation': 'Ratio: 4 cups : 6 people = x cups : 15 people. x = (4 × 15) ÷ 6 = 10 cups.'},
                    {'content': '12 cups', 'is_correct': False, 'explanation': 'This is too much broth for 15 people.'},
                    {'content': '15 cups', 'is_correct': False, 'explanation': 'This would be 1 cup per person, which is excessive.'}
                ]
            },

            # ALGEBRAIC REASONING (12 questions)
            {
                'content': 'Solve for y: 3y + 8 = 2y - 5',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['algebraic_reasoning', 'linear_equations', 'solving'],
                'choices': [
                    {'content': '-13', 'is_correct': True, 'explanation': '3y + 8 = 2y - 5. Subtract 2y: y + 8 = -5. Subtract 8: y = -13.'},
                    {'content': '-3', 'is_correct': False, 'explanation': 'Check your algebra steps carefully.'},
                    {'content': '3', 'is_correct': False, 'explanation': 'This would not satisfy the original equation.'},
                    {'content': '13', 'is_correct': False, 'explanation': 'Check the signs in your calculation.'}
                ]
            },
            {
                'content': 'Which expression is equivalent to (x + 3)(x - 4)?',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['algebraic_reasoning', 'polynomials', 'factoring'],
                'choices': [
                    {'content': 'x² - 12', 'is_correct': False, 'explanation': 'This is missing the linear term.'},
                    {'content': 'x² + 7x - 12', 'is_correct': False, 'explanation': 'The coefficient of x should be negative.'},
                    {'content': 'x² - x - 12', 'is_correct': True, 'explanation': '(x + 3)(x - 4) = x² - 4x + 3x - 12 = x² - x - 12.'},
                    {'content': 'x² - 7x + 12', 'is_correct': False, 'explanation': 'Check the signs when multiplying.'}
                ]
            },
            {
                'content': 'If f(x) = 2x - 7, what is f(5)?',
                'type': 'multiple_choice',
                'points': 3,
                'difficulty': 'easy',
                'tags': ['algebraic_reasoning', 'functions', 'evaluation'],
                'choices': [
                    {'content': '3', 'is_correct': True, 'explanation': 'f(5) = 2(5) - 7 = 10 - 7 = 3.'},
                    {'content': '7', 'is_correct': False, 'explanation': 'You forgot to subtract 7.'},
                    {'content': '10', 'is_correct': False, 'explanation': 'You forgot to subtract 7 from 2(5).'},
                    {'content': '17', 'is_correct': False, 'explanation': 'Check your calculation: 2(5) - 7 ≠ 17.'}
                ]
            },
            {
                'content': 'What is the slope of the line passing through points (2, 5) and (6, 13)?',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['algebraic_reasoning', 'linear_functions', 'slope'],
                'choices': [
                    {'content': '2', 'is_correct': True, 'explanation': 'Slope = (13 - 5) ÷ (6 - 2) = 8 ÷ 4 = 2.'},
                    {'content': '4', 'is_correct': False, 'explanation': 'This is the change in x, not the slope.'},
                    {'content': '8', 'is_correct': False, 'explanation': 'This is the change in y, not the slope.'},
                    {'content': '1/2', 'is_correct': False, 'explanation': 'This is the reciprocal of the correct slope.'}
                ]
            },
            {
                'content': 'Solve for x: x² - 9 = 0',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['algebraic_reasoning', 'quadratic_equations', 'factoring'],
                'choices': [
                    {'content': 'x = 3', 'is_correct': False, 'explanation': 'This is only one solution. Quadratic equations have two solutions.'},
                    {'content': 'x = -3', 'is_correct': False, 'explanation': 'This is only one solution. What about the positive solution?'},
                    {'content': 'x = ±3', 'is_correct': True, 'explanation': 'x² - 9 = 0, so x² = 9, therefore x = ±3.'},
                    {'content': 'x = 9', 'is_correct': False, 'explanation': 'Check: 9² - 9 = 81 - 9 = 72 ≠ 0.'}
                ]
            },
            {
                'content': 'Which inequality represents "x is at least 7"?',
                'type': 'multiple_choice',
                'points': 3,
                'difficulty': 'easy',
                'tags': ['algebraic_reasoning', 'inequalities', 'translation'],
                'choices': [
                    {'content': 'x > 7', 'is_correct': False, 'explanation': 'This means x is greater than 7, not "at least 7."'},
                    {'content': 'x ≥ 7', 'is_correct': True, 'explanation': '"At least 7" means 7 or greater, which is x ≥ 7.'},
                    {'content': 'x < 7', 'is_correct': False, 'explanation': 'This means x is less than 7, which is the opposite.'},
                    {'content': 'x ≤ 7', 'is_correct': False, 'explanation': 'This means x is at most 7, not at least 7.'}
                ]
            },
            {
                'content': 'If y = 3x + 2 and x = 4, what is the value of y?',
                'type': 'multiple_choice',
                'points': 3,
                'difficulty': 'easy',
                'tags': ['algebraic_reasoning', 'linear_equations', 'substitution'],
                'choices': [
                    {'content': '11', 'is_correct': False, 'explanation': 'Check your arithmetic: 3(4) + 2 ≠ 11.'},
                    {'content': '14', 'is_correct': True, 'explanation': 'y = 3(4) + 2 = 12 + 2 = 14.'},
                    {'content': '15', 'is_correct': False, 'explanation': 'This is too high. Recalculate 3(4) + 2.'},
                    {'content': '18', 'is_correct': False, 'explanation': 'This would be 3(4) + 6, not 3(4) + 2.'}
                ]
            },
            {
                'content': 'Factor completely: x² + 7x + 12',
                'type': 'multiple_choice',
                'points': 5,
                'difficulty': 'hard',
                'tags': ['algebraic_reasoning', 'polynomials', 'factoring'],
                'choices': [
                    {'content': '(x + 3)(x + 4)', 'is_correct': True, 'explanation': 'Two numbers that multiply to 12 and add to 7 are 3 and 4.'},
                    {'content': '(x + 2)(x + 6)', 'is_correct': False, 'explanation': 'Check: 2 + 6 = 8, not 7.'},
                    {'content': '(x + 1)(x + 12)', 'is_correct': False, 'explanation': 'Check: 1 + 12 = 13, not 7.'},
                    {'content': '(x - 3)(x - 4)', 'is_correct': False, 'explanation': 'This would give x² - 7x + 12, not x² + 7x + 12.'}
                ]
            },
            {
                'content': 'What is the y-intercept of the equation y = -2x + 5?',
                'type': 'multiple_choice',
                'points': 3,
                'difficulty': 'easy',
                'tags': ['algebraic_reasoning', 'linear_functions', 'intercepts'],
                'choices': [
                    {'content': '-2', 'is_correct': False, 'explanation': 'This is the slope, not the y-intercept.'},
                    {'content': '2', 'is_correct': False, 'explanation': 'This is the negative of the slope.'},
                    {'content': '5', 'is_correct': True, 'explanation': 'In y = mx + b form, b is the y-intercept. Here b = 5.'},
                    {'content': '-5', 'is_correct': False, 'explanation': 'The y-intercept is positive 5, not negative 5.'}
                ]
            },
            {
                'content': 'Solve for a: 2a + 3 = a - 7',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['algebraic_reasoning', 'linear_equations', 'solving'],
                'choices': [
                    {'content': '-10', 'is_correct': True, 'explanation': '2a + 3 = a - 7. Subtract a: a + 3 = -7. Subtract 3: a = -10.'},
                    {'content': '-4', 'is_correct': False, 'explanation': 'Check your algebra steps.'},
                    {'content': '4', 'is_correct': False, 'explanation': 'This would not satisfy the original equation.'},
                    {'content': '10', 'is_correct': False, 'explanation': 'Check the sign of your answer.'}
                ]
            },
            {
                'content': 'Which expression is equivalent to 3(x - 2) + 4x?',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['algebraic_reasoning', 'expressions', 'simplifying'],
                'choices': [
                    {'content': '3x + 2', 'is_correct': False, 'explanation': 'You need to distribute the 3 and combine like terms.'},
                    {'content': '7x - 2', 'is_correct': False, 'explanation': 'Check your distribution: 3(x - 2) = 3x - 6, not 3x - 2.'},
                    {'content': '7x - 6', 'is_correct': True, 'explanation': '3(x - 2) + 4x = 3x - 6 + 4x = 7x - 6.'},
                    {'content': '7x + 6', 'is_correct': False, 'explanation': 'The sign should be negative: 3(-2) = -6.'}
                ]
            },
            {
                'content': 'If 2x + y = 10 and x = 3, what is y?',
                'type': 'multiple_choice',
                'points': 3,
                'difficulty': 'easy',
                'tags': ['algebraic_reasoning', 'systems', 'substitution'],
                'choices': [
                    {'content': '2', 'is_correct': False, 'explanation': 'Check: 2(3) + 2 = 8, not 10.'},
                    {'content': '4', 'is_correct': True, 'explanation': '2(3) + y = 10, so 6 + y = 10, therefore y = 4.'},
                    {'content': '6', 'is_correct': False, 'explanation': 'This is the value of 2x, not y.'},
                    {'content': '10', 'is_correct': False, 'explanation': 'This is the total, not the value of y alone.'}
                ]
            },

            # GEOMETRIC AND SPATIAL REASONING (6 questions)
            {
                'content': 'What is the area of a rectangle with length 8 inches and width 6 inches?',
                'type': 'multiple_choice',
                'points': 3,
                'difficulty': 'easy',
                'tags': ['geometric_reasoning', 'area', 'rectangles'],
                'choices': [
                    {'content': '14 square inches', 'is_correct': False, 'explanation': 'This is the perimeter, not the area.'},
                    {'content': '28 square inches', 'is_correct': False, 'explanation': 'This is twice the perimeter.'},
                    {'content': '48 square inches', 'is_correct': True, 'explanation': 'Area = length × width = 8 × 6 = 48 square inches.'},
                    {'content': '96 square inches', 'is_correct': False, 'explanation': 'This is twice the correct area.'}
                ]
            },
            {
                'content': 'A right triangle has legs of length 3 and 4. What is the length of the hypotenuse?',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['geometric_reasoning', 'pythagorean_theorem', 'triangles'],
                'choices': [
                    {'content': '5', 'is_correct': True, 'explanation': 'Using Pythagorean theorem: 3² + 4² = 9 + 16 = 25, so hypotenuse = √25 = 5.'},
                    {'content': '7', 'is_correct': False, 'explanation': 'This is 3 + 4, but you need to use the Pythagorean theorem.'},
                    {'content': '12', 'is_correct': False, 'explanation': 'This is 3 × 4, not the hypotenuse length.'},
                    {'content': '25', 'is_correct': False, 'explanation': 'This is 3² + 4², but you need to take the square root.'}
                ]
            },
            {
                'content': 'What is the circumference of a circle with radius 7 units? (Use π ≈ 3.14)',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['geometric_reasoning', 'circles', 'circumference'],
                'choices': [
                    {'content': '21.98 units', 'is_correct': False, 'explanation': 'This is the area, not circumference.'},
                    {'content': '43.96 units', 'is_correct': True, 'explanation': 'Circumference = 2πr = 2 × 3.14 × 7 = 43.96 units.'},
                    {'content': '153.86 units', 'is_correct': False, 'explanation': 'This is the area of the circle.'},
                    {'content': '87.92 units', 'is_correct': False, 'explanation': 'This is twice the correct circumference.'}
                ]
            },
            {
                'content': 'A cube has a volume of 64 cubic units. What is the length of each edge?',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['geometric_reasoning', 'volume', 'cubes'],
                'choices': [
                    {'content': '4 units', 'is_correct': True, 'explanation': 'Volume = edge³, so 64 = edge³. Taking cube root: edge = 4 units.'},
                    {'content': '8 units', 'is_correct': False, 'explanation': 'This would give volume = 8³ = 512, not 64.'},
                    {'content': '16 units', 'is_correct': False, 'explanation': 'This is too large for the given volume.'},
                    {'content': '21.33 units', 'is_correct': False, 'explanation': 'This is 64 ÷ 3, which is not the cube root.'}
                ]
            },
            {
                'content': 'What is the perimeter of a triangle with sides 5, 12, and 13 units?',
                'type': 'multiple_choice',
                'points': 3,
                'difficulty': 'easy',
                'tags': ['geometric_reasoning', 'perimeter', 'triangles'],
                'choices': [
                    {'content': '25 units', 'is_correct': False, 'explanation': 'Check your addition: 5 + 12 + 13 ≠ 25.'},
                    {'content': '30 units', 'is_correct': True, 'explanation': 'Perimeter = sum of all sides = 5 + 12 + 13 = 30 units.'},
                    {'content': '35 units', 'is_correct': False, 'explanation': 'This is too large. Add the sides carefully.'},
                    {'content': '60 units', 'is_correct': False, 'explanation': 'This is twice the correct perimeter.'}
                ]
            },
            {
                'content': 'A rectangular garden is 15 feet long and 8 feet wide. If you want to put a fence around the entire perimeter, how many feet of fencing do you need?',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['geometric_reasoning', 'perimeter', 'rectangles', 'applications'],
                'choices': [
                    {'content': '23 feet', 'is_correct': False, 'explanation': 'This is length + width, not the full perimeter.'},
                    {'content': '46 feet', 'is_correct': True, 'explanation': 'Perimeter = 2(length + width) = 2(15 + 8) = 2(23) = 46 feet.'},
                    {'content': '92 feet', 'is_correct': False, 'explanation': 'This is twice the correct perimeter.'},
                    {'content': '120 feet', 'is_correct': False, 'explanation': 'This is the area, not the perimeter.'}
                ]
            },

            # PROBABILISTIC AND STATISTICAL REASONING (5 questions)
            {
                'content': 'A bag contains 5 red balls and 3 blue balls. If you draw one ball at random, what is the probability it will be red?',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['statistical_reasoning', 'probability', 'basic_probability'],
                'choices': [
                    {'content': '3/8', 'is_correct': False, 'explanation': 'This is the probability of drawing a blue ball.'},
                    {'content': '5/8', 'is_correct': True, 'explanation': 'P(red) = favorable outcomes / total outcomes = 5 / (5 + 3) = 5/8.'},
                    {'content': '1/2', 'is_correct': False, 'explanation': 'This would be true if there were equal numbers of each color.'},
                    {'content': '5/3', 'is_correct': False, 'explanation': 'Probabilities cannot be greater than 1.'}
                ]
            },
            {
                'content': 'The following data represents test scores: 85, 90, 78, 92, 88. What is the mean (average) score?',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['statistical_reasoning', 'mean', 'central_tendency'],
                'choices': [
                    {'content': '85.5', 'is_correct': False, 'explanation': 'Check your addition and division.'},
                    {'content': '86.6', 'is_correct': True, 'explanation': 'Mean = (85 + 90 + 78 + 92 + 88) ÷ 5 = 433 ÷ 5 = 86.6.'},
                    {'content': '88', 'is_correct': False, 'explanation': 'This is one of the data values, not the mean.'},
                    {'content': '90', 'is_correct': False, 'explanation': 'This is the highest value, not the mean.'}
                ]
            },
            {
                'content': 'In a deck of 52 cards, what is the probability of drawing a heart?',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['statistical_reasoning', 'probability', 'cards'],
                'choices': [
                    {'content': '1/4', 'is_correct': True, 'explanation': 'There are 13 hearts in 52 cards, so P(heart) = 13/52 = 1/4.'},
                    {'content': '1/13', 'is_correct': False, 'explanation': 'This would be the probability of drawing a specific card.'},
                    {'content': '1/2', 'is_correct': False, 'explanation': 'This is too high for one suit out of four.'},
                    {'content': '13/39', 'is_correct': False, 'explanation': 'This uses the wrong denominator.'}
                ]
            },
            {
                'content': 'A survey of 40 students found that 25 like pizza and 15 like burgers. What percentage of students like pizza?',
                'type': 'multiple_choice',
                'points': 4,
                'difficulty': 'medium',
                'tags': ['statistical_reasoning', 'percentages', 'data_analysis'],
                'choices': [
                    {'content': '25%', 'is_correct': False, 'explanation': 'This is the raw number, not the percentage.'},
                    {'content': '37.5%', 'is_correct': False, 'explanation': 'This is the percentage who like burgers.'},
                    {'content': '62.5%', 'is_correct': True, 'explanation': 'Percentage = (25/40) × 100% = 62.5%.'},
                    {'content': '75%', 'is_correct': False, 'explanation': 'This is too high for the given data.'}
                ]
            },
            {
                'content': 'If you flip a fair coin 3 times, what is the probability of getting exactly 2 heads?',
                'type': 'multiple_choice',
                'points': 5,
                'difficulty': 'hard',
                'tags': ['statistical_reasoning', 'probability', 'combinations'],
                'choices': [
                    {'content': '1/4', 'is_correct': False, 'explanation': 'This is too low. Consider all possible arrangements.'},
                    {'content': '3/8', 'is_correct': True, 'explanation': 'Possible outcomes with 2 heads: HHT, HTH, THH. P = 3/8.'},
                    {'content': '1/2', 'is_correct': False, 'explanation': 'This is too high for exactly 2 heads in 3 flips.'},
                    {'content': '2/3', 'is_correct': False, 'explanation': 'This doesn\'t account for all possible outcomes.'}
                ]
            }
        ]
        
        # Add questions to the exam
        for i, q_data in enumerate(questions_data):
            question = Question(
                exam_id=math_exam.id,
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
        print(f"✅ Created Comprehensive TSI Mathematics Exam with {len(questions_data)} questions")
        print(f"📊 Total Points: {total_points}")
        print(f"🎯 Question Distribution:")
        print(f"   • Quantitative Reasoning: 12 questions (36-45 points)")
        print(f"   • Algebraic Reasoning: 12 questions (36-48 points)")
        print(f"   • Geometric and Spatial Reasoning: 6 questions (18-24 points)")
        print(f"   • Probabilistic and Statistical Reasoning: 5 questions (20-25 points)")
        print(f"📈 Difficulty Levels:")
        easy_count = len([q for q in questions_data if q['difficulty'] == 'easy'])
        medium_count = len([q for q in questions_data if q['difficulty'] == 'medium'])
        hard_count = len([q for q in questions_data if q['difficulty'] == 'hard'])
        print(f"   • Easy: {easy_count} questions")
        print(f"   • Medium: {medium_count} questions") 
        print(f"   • Hard: {hard_count} questions")

if __name__ == '__main__':
    create_comprehensive_math_bank()
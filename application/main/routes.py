

from flask import render_template, Blueprint, request
from application.data.main_data import latest, earliest, next_draw
from application.data.user_search import (generate_percentage, white_balls, red_balls,
                                          get_streak, get_drought,
                                          get_red_drought, get_red_streak,
                                          monthly_number, monthly_number_red,
                                          yearly_number, yearly_number_red)
from application.data.matrix_data import m_data
from application.data.user_search_monthly import per_month, white_monthly_winners
from application.data.user_search_monthly_red import red_monthly_winners
from application.data.user_search_yearly import per_year, white_yearly_winners
from application.data.user_search_yearly_red import red_yearly_winners
from application.data.recent_winners import get_recent
from application.data.all_time_winners_white import all_time_white_winners
from application.data.all_time_winners_red import all_time_red_winners
from application.data.recent_winners_white import recent_white_winners
from application.data.recent_winners_red import recent_red_winners

powerball = Blueprint('powerball', __name__)

@powerball.route('/')
def home():
    return render_template('index.html', latest=latest)

@powerball.route('/rules', methods=['POST', 'GET'])
def rules():
    return render_template('rules.html')

@powerball.route('/all_time_winners', methods=['POST', 'GET'])
def all_time_winners():
    # Generate bar charts for all time winners
    white_all_time = all_time_white_winners()
    red_all_time = all_time_red_winners()
    return render_template('winners.html', 
                            white_all_time=white_all_time, 
                            red_all_time=red_all_time
                            )

@powerball.route('/top_6_months', methods=['POST', 'GET'])
def top_6_months():
    # Generate bar charts for top 6 months
    white_top_6 = recent_white_winners()
    red_top_6 = recent_red_winners()
    return render_template('winners_6m.html', 
                            white_top_6=white_top_6, 
                            red_top_6=red_top_6
                            )

@powerball.route('/recent_winners', methods=['POST', 'GET'])
def recent_winners():
    # Get recent powerball winners with draw dates
    recent = get_recent()
    return render_template('recent_winners.html', 
                            recent = recent
                            )

@powerball.route('/search', methods=['POST', 'GET'])
def search():
    number = None
    if request.method == 'POST':
        # Get user input for a powerball number they want to search
        number = int(request.form['number_input'])

        # if user number is less than 70, then fetch white balls
        if number < 70:
            # Get number of times searched number appears
            white_occurrences = white_balls(number)
            # Generate percentage
            white_percentage = generate_percentage(white_occurrences)

            white_droughts = get_drought(number)
            white_streaks = get_streak(number)

            monthly_winners = monthly_number(number)
            months = {1:0, 2:0, 3:0, 4:0, 5:0, 6:0, 7:0, 8:0, 9:0, 10:0, 11:0, 12:0}
            pm = per_month(monthly_winners, months)
            chart_white_monthly = white_monthly_winners(number, pm)

            yearly_winners = yearly_number(number)
            py = per_year(yearly_winners)
            chart_white_yearly = white_yearly_winners(number, py)

            # if user number is less than 26, then fetch both white and red balls 
            if number <= 26:
                red_occurrences = red_balls(number)
                red_percentage = generate_percentage(red_occurrences)
                red_drought = get_red_drought(number)
                red_streak = get_red_streak(number)

                monthly_winner_red = monthly_number_red(number)
                months_red = {1:0, 2:0, 3:0, 4:0, 5:0, 6:0, 7:0, 8:0, 9:0, 10:0, 11:0, 12:0}
                pm_red = per_month(monthly_winner_red, months_red)
                chart_red_monthly = red_monthly_winners(number, pm_red)

                yearly_winner_red = yearly_number_red(number)
                py_red = per_year(yearly_winner_red)
                chart_red_yearly = red_yearly_winners(number, py_red)
                
                return render_template('search.html', number=number, 
                                        red_occurrences=red_occurrences, 
                                        red_percentage=red_percentage, 
                                        red_drought=red_drought,
                                        red_streak=red_streak,
                                        white_occurrences=white_occurrences, 
                                        white_percentage=white_percentage, 
                                        white_droughts=white_droughts,
                                        white_streaks=white_streaks,
                                        earliest=earliest,
                                        latest=latest,
                                        chart_white_monthly = chart_white_monthly,
                                        chart_red_monthly = chart_red_monthly,
                                        chart_white_yearly = chart_white_yearly,
                                        chart_red_yearly = chart_red_yearly
                                        )

            return render_template('search.html', number=number, 
                                    white_occurrences=white_occurrences, 
                                    white_percentage=white_percentage, 
                                    earliest=earliest,
                                    latest=latest,
                                    white_droughts=white_droughts,
                                    white_streaks=white_streaks,
                                    chart_white_monthly = chart_white_monthly,
                                    chart_white_yearly = chart_white_yearly
                                    )
    
    return render_template('search.html', number=number)


@powerball.route('/winning_hands_white', methods=['POST', 'GET'])
def winning_hands_white():
    splits = {
              'all-time': [3528, 3609, 7230],
              'six-months': [194, 203, 400],
              'recent-trends': [56, 73, 130]
            }

    sets = {
            'all-time' : [928, 1010, 1058, 1065, 1007, 1054, 1108, 7230],
            'six-months' : [65, 60, 46, 48, 60, 71, 50, 400],
            'recent-trends' : [23, 15, 10, 16, 23, 24, 19, 130]
    }

    winning_hands = {
                     'singles': [237, 9, 2], 'pairs': [750, 40, 13], 
                     'two_pairs': [273, 19, 7], 'three_of_set': [154, 12, 4], 
                     'full_house': [21, 0, 0], 'poker': [11, 0, 0], 'flush': [0, 0, 0]
                     }
    total_winning_hands = sum(values[0] for values in winning_hands.values())
    total_winning_hands_6 = sum(values[1] for values in winning_hands.values())
    total_winning_hands_recent = sum(values[2] for values in winning_hands.values())

    pair_count = {
                  1: [90, 9, 3], 10: [97, 5, 1], 20: [122, 2, 0], 30: [112, 5, 3], 
                  40: [96, 6, 2], 50: [112, 8, 2], 60: [120, 5, 2]
                }
    total_pairs = sum(values[0] for values in pair_count.values())
    total_pairs_6 = sum(values[1] for values in pair_count.values())
    total_pairs_recent = sum(values[2] for values in pair_count.values())

    return render_template('winning_hands.html',
                           splits=splits,
                           sets=sets,
                           winning_hands=winning_hands,
                           total_winning_hands=total_winning_hands,
                           total_winning_hands_6=total_winning_hands_6,
                           total_winning_hands_recent=total_winning_hands_recent, 
                           pair_count=pair_count, 
                           total_pairs=total_pairs,
                           total_pairs_6=total_pairs_6,
                           total_pairs_recent=total_pairs_recent
                           )

@powerball.route('/winning_hands_red', methods=['POST', 'GET'])
def winning_hands_red():
    splits = {
              'all-time': [715, 731, 1446],
              'six-months': [41, 39, 80], 
              'recent-trends': [10, 16, 26]
            }

    sets = {
            'all-time' : [511, 524, 411, 1446],
            'six-months' : [30, 30, 20, 80],
            'recent-trends' : [6, 11, 9, 26]
           }

    return render_template('winning_hands_red.html', 
                           splits=splits,
                           sets=sets
                           )

@powerball.route('/trends', methods=['POST', 'GET'])
def trends():
    white_numbers_6 = [
                       7, 7, 9, 9, 7, 8, 4, 7, 7, 5, 
                       4, 4, 6, 8, 7, 6, 7, 6, 7, 2, 
                       6, 2, 5, 3, 5, 5, 4, 6, 8, 5, 
                       4, 5, 5, 4, 3, 7, 5, 7, 3, 7, 
                       6, 7, 3, 10, 6, 5, 4, 6, 6, 9, 
                       7, 3, 4, 8, 9, 7, 7, 10, 7, 5, 
                       4, 2, 3, 6, 7, 5, 6, 6, 6
                    ]

    white_numbers_trends = [
                        5, 2, 4, 2, 1, 3, 2, 2, 2, 1, 
                        2, 1, 2, 0, 2, 1, 1, 2, 3, 0, 
                        0, 0, 2, 0, 1, 0, 2, 3, 2, 0, 
                        2, 1, 2, 3, 1, 3, 1, 2, 1, 2, 
                        3, 1, 2, 4, 3, 2, 2, 2, 2, 2, 
                        5, 2, 1, 2, 3, 4, 2, 3, 0, 4, 
                        1, 1, 0, 2, 1, 3, 2, 3, 2
                    ]

    red_numbers_6 = [
                     2, 4, 6, 3, 4, 1, 4, 2, 4, 3, 
                     3, 2, 3, 4, 1, 3, 4, 2, 5, 4, 
                     2, 3, 5, 1, 5, 0
                    ]

    red_numbers_trends = [
                          0, 1, 1, 1, 1, 0, 1, 1, 0, 0, 
                          1, 2, 1, 0, 0, 2, 2, 0, 3, 1, 
                          2, 1, 2, 0, 3, 0
                         ]
                         
    return render_template('trends.html',
                            white_numbers_6 = white_numbers_6,
                            white_numbers_trends = white_numbers_trends,
                            red_numbers_6 = red_numbers_6,
                            red_numbers_trends = red_numbers_trends
                          )

@powerball.route('/powerball_matrix', methods=['POST', 'GET'])
def powerball_matrix():
    number = None
    if request.method == 'POST':
        # Get user input for a powerball number they want to search
        number = int(request.form['matrix-input'])

    return render_template('powerball_matrix.html', 
                            number=number, 
                            m_data=m_data
                            )

@powerball.route('/fun_facts', methods=['POST', 'GET'])
def fun_facts():
    return render_template('fun_facts.html')

@powerball.route('/probabilities', methods=['POST', 'GET'])
def probabilities():
    draw = next_draw().strftime('%m-%d-%Y')
    white_numbers = [
                     6.84, 7.68, 8.74, 6.79, 6.50, 7.09, 6.63, 6.44, 7.17, 6.88, 
                     6.98, 7.11, 5.97, 6.30, 6.91, 7.56, 7.13, 7.21, 7.68, 6.76, 
                     8.17, 6.30, 8.62, 6.87, 5.93, 5.67, 8.32, 8.91, 6.75, 6.55, 
                     7.43, 7.92, 7.82, 5.88, 6.49, 8.74, 8.21, 6.41, 7.65, 7.34, 
                     6.34, 7.32, 7.21, 8.41, 7.32, 5.95, 7.46, 6.66, 6.05, 7.38, 
                     7.12, 7.58, 7.87, 7.34, 6.57, 7.48, 7.28, 7.43, 8.02, 7.08, 
                     8.61, 7.62, 7.67, 9.01, 6.32, 7.51, 7.79, 7.22, 8.03
                ]
    red_numbers = [
                   4.22, 3.90, 4.26, 4.89, 4.13, 3.58, 3.13, 3.04, 4.11, 3.69, 
                   3.51, 3.39, 3.81, 4.36, 3.37, 2.86, 3.05, 4.10, 3.72, 4.79, 
                   4.57, 3.01, 3.97, 4.37, 4.31, 3.86
                   ]
    return render_template('probabilities.html', 
                            draw=draw,
                            white_numbers=white_numbers, 
                            red_numbers=red_numbers
                        )

@powerball.route('/predictions', methods=['POST', 'GET'])
def predictions():
    draw = next_draw().strftime('%m-%d-%Y')
    white_numbers = [
                     [1, 39, 57, 61, 67],
                     [15, 22, 47, 62, 64],
                     [11, 25, 28, 49, 68],
                     [1, 21, 24, 27, 42],
                     [5, 16, 29, 51, 57]
                     ]
    red_numbers = [3, 4, 10, 19, 22]
    return render_template('predictions.html',
                            draw=draw, 
                            white_numbers=white_numbers, 
                            red_numbers=red_numbers
                            )
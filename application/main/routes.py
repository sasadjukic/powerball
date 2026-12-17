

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
              'all-time': [3521, 3596, 7210],
              'six-months': [195, 202, 400],
              'recent-trends': [60, 69, 130]
            }

    sets = {
            'all-time' : [925, 1009, 1056, 1064, 1004, 1048, 1104, 7210],
            'six-months' : [63, 62, 48, 47, 62, 69, 49, 400],
            'recent-trends' : [24, 17, 10, 17, 24, 23, 15, 130]
    }

    winning_hands = {
                     'singles': [237, 10, 2], 'pairs': [747, 38, 12], 
                     'two_pairs': [273, 21, 9], 'three_of_set': [153, 11, 3], 
                     'full_house': [21, 0, 0], 'poker': [11, 0, 0], 'flush': [0, 0, 0]
                     }
    total_winning_hands = sum(values[0] for values in winning_hands.values())
    total_winning_hands_6 = sum(values[1] for values in winning_hands.values())
    total_winning_hands_recent = sum(values[2] for values in winning_hands.values())

    pair_count = {
                  1: [89, 8, 2], 10: [97, 5, 1], 20: [122, 2, 0], 30: [112, 5, 3], 
                  40: [95, 6, 1], 50: [112, 8, 4], 60: [119, 4, 1]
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
              'all-time': [713, 729, 1442],
              'six-months': [41, 39, 80], 
              'recent-trends': [10, 16, 26]
            }

    sets = {
            'all-time' : [509, 523, 410, 1442],
            'six-months' : [28, 32, 20, 80],
            'recent-trends' : [6, 11, 9, 26]
           }

    return render_template('winning_hands_red.html', 
                           splits=splits,
                           sets=sets
                           )

@powerball.route('/trends', methods=['POST', 'GET'])
def trends():
    white_numbers_6 = [
                       7, 7, 9, 9, 7, 6, 4, 7, 7, 4, 
                       4, 4, 6, 8, 7, 7, 8, 6, 8, 3, 
                       7, 2, 5, 3, 6, 6, 3, 5, 8, 5, 
                       3, 5, 5, 4, 3, 7, 5, 7, 3, 6, 
                       5, 7, 3, 11, 7, 4, 4, 8, 7, 9, 
                       7, 1, 5, 7, 9, 7, 8, 9, 7, 6, 
                       5, 3, 3, 5, 6, 3, 6, 6, 6
                    ]

    white_numbers_trends = [
                        6, 2, 3, 3, 2, 1, 2, 3, 2, 0, 
                        2, 1, 2, 0, 3, 1, 1, 3, 4, 0, 
                        1, 0, 2, 0, 1, 1, 1, 2, 2, 0, 
                        2, 2, 2, 3, 1, 3, 1, 2, 1, 1, 
                        2, 2, 2, 5, 3, 1, 2, 3, 3, 3, 
                        5, 0, 1, 2, 3, 4, 3, 2, 0, 4, 
                        1, 1, 0, 1, 0, 1, 2, 3, 2
                    ]

    red_numbers_6 = [
                     2, 4, 5, 3, 4, 1, 4, 1, 4, 3, 
                     3, 3, 4, 4, 2, 3, 4, 2, 4, 4, 
                     2, 3, 6, 1, 4, 0
                    ]

    red_numbers_trends = [
                          1, 1, 0, 1, 2, 0, 1, 0, 0, 0, 
                          1, 2, 1, 0, 0, 2, 2, 0, 3, 1, 
                          2, 1, 3, 0, 2, 0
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
                     7.23, 7.47, 7.66, 7.67, 6.59, 7.36, 6.97, 6.31, 6.68, 6.91, 
                     7.31, 7.04, 5.17, 7.03, 6.94, 7.58, 7.28, 6.98, 7.31, 7.12, 
                     8.56, 6.63, 8.36, 6.89, 6.53, 6.05, 8.19, 8.34, 6.99, 7.46, 
                     6.91, 8.61, 8.22, 6.09, 6.21, 8.18, 7.66, 6.43, 7.48, 7.21, 
                     6.99, 7.21, 7.13, 8.08, 7.58, 5.67, 7.15, 7.01, 6.06, 6.85, 
                     7.03, 7.43, 7.44, 6.99, 6.33, 7.18, 7.44, 7.49, 8.17, 7.14, 
                     9.49, 7.83, 8.33, 8.77, 6.14, 7.14, 7.45, 7.04, 7.83
                ]
    red_numbers = [
                   4.04, 3.77, 4.32, 4.92, 4.30, 3.46, 3.27, 3.34, 4.44, 3.60, 
                   3.22, 3.59, 3.41, 4.59, 3.25, 2.76, 2.89, 4.12, 4.16, 4.20, 
                   4.27, 3.63, 3.98, 4.61, 4.25, 3.61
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
                     [27, 46, 50, 61, 68],
                     [2, 12, 14, 24, 61],
                     [13, 17, 21, 49, 64],
                     [1, 17, 35, 40, 42],
                     [11, 14, 17, 29, 60]
                     ]
    red_numbers = [4, 5, 8, 21, 23]
    return render_template('predictions.html',
                            draw=draw, 
                            white_numbers=white_numbers, 
                            red_numbers=red_numbers
                            )
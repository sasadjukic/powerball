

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
              'all-time': [3513, 3589, 7195],
              'six-months': [194, 203, 400],
              'recent-trends': [60, 68, 130]
            }

    sets = {
            'all-time' : [922, 1006, 1055, 1063, 1003, 1043, 1103, 7195],
            'six-months' : [62, 61, 48, 49, 64, 66, 50, 400],
            'recent-trends' : [22, 16, 12, 21, 25, 19, 15, 130]
    }

    winning_hands = {
                     'singles': [237, 10, 2], 'pairs': [746, 39, 12], 
                     'two_pairs': [272, 21, 10], 'three_of_set': [152, 10, 2], 
                     'full_house': [21, 0, 0], 'poker': [11, 0, 0], 'flush': [0, 0, 0]
                     }
    total_winning_hands = sum(values[0] for values in winning_hands.values())
    total_winning_hands_6 = sum(values[1] for values in winning_hands.values())
    total_winning_hands_recent = sum(values[2] for values in winning_hands.values())

    pair_count = {
                  1: [89, 8, 2], 10: [96, 4, 0], 20: [122, 2, 1], 30: [112, 5, 3], 
                  40: [95, 7, 1], 50: [112, 9, 4], 60: [119, 4, 1]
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
              'all-time': [712, 727, 1439],
              'six-months': [41, 39, 80], 
              'recent-trends': [11, 15, 26]
            }

    sets = {
            'all-time' : [509, 521, 409, 1439],
            'six-months' : [29, 31, 20, 80],
            'recent-trends' : [7, 10, 9, 26]
           }

    return render_template('winning_hands_red.html', 
                           splits=splits,
                           sets=sets
                           )

@powerball.route('/trends', methods=['POST', 'GET'])
def trends():
    white_numbers_6 = [
                       5, 6, 11, 9, 7, 6, 4, 7, 7, 4, 
                       4, 4, 7, 8, 6, 7, 8, 6, 7, 3, 
                       7, 2, 5, 4, 6, 6, 3, 4, 8, 5, 
                       4, 5, 4, 5, 3, 7, 5, 8, 3, 6, 
                       5, 7, 4, 12, 7, 4, 4, 8, 7, 10, 
                       6, 1, 6, 6, 7, 6, 8, 9, 7, 7, 
                       5, 3, 3, 5, 6, 4, 5, 6, 6
                    ]

    white_numbers_trends = [
                        4, 1, 4, 3, 2, 1, 2, 3, 2, 0, 
                        2, 1, 3, 0, 2, 1, 1, 3, 3, 0, 
                        1, 1, 2, 1, 1, 1, 1, 2, 2, 0, 
                        2, 3, 1, 4, 2, 3, 2, 3, 1, 1, 
                        2, 3, 2, 5, 3, 2, 2, 3, 2, 3, 
                        5, 0, 1, 1, 1, 3, 3, 2, 0, 4, 
                        1, 1, 0, 1, 0, 1, 1, 3, 3
                    ]

    red_numbers_6 = [
                     2, 5, 5, 3, 4, 1, 4, 1, 4, 3, 
                     2, 3, 4, 5, 2, 2, 4, 2, 4, 5, 
                     2, 3, 6, 1, 3, 0
                    ]

    red_numbers_trends = [
                          1, 1, 0, 1, 2, 0, 1, 0, 1, 0, 
                          1, 2, 1, 0, 0, 1, 2, 0, 3, 2, 
                          2, 1, 3, 0, 1, 0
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
                     7.02, 7.04, 8.46, 7.12, 6.64, 7.30, 7.07, 6.79, 6.61, 6.17, 
                     6.93, 7.46, 5.77, 6.75, 6.86, 7.24, 7.26, 7.56, 7.85, 6.98, 
                     8.77, 6.28, 8.74, 7.22, 6.41, 5.78, 8.56, 8.41, 6.50, 7.21, 
                     6.78, 8.43, 9.11, 6.09, 6.43, 8.03, 7.81, 7.13, 7.40, 7.37, 
                     6.43, 7.34, 6.84, 8.11, 7.28, 5.66, 7.70, 6.34, 5.84, 7.14, 
                     6.09, 7.52, 7.87, 7.62, 6.44, 7.23, 7.29, 6.93, 8.13, 6.60, 
                     8.29, 7.68, 8.00, 9.58, 6.82, 7.28, 7.39, 6.75, 8.47
                ]
    red_numbers = [
                   4.12, 4.54, 4.26, 4.46, 4.11, 3.31, 3.37, 3.11, 4.27, 3.50, 
                   3.46, 3.33, 3.90, 4.60, 3.35, 2.92, 3.24, 4.16, 3.50, 4.30, 
                   4.54, 3.72, 3.65, 4.15, 4.29, 3.84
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
                     [4, 16, 45, 54, 64],
                     [6, 17, 18, 68, 69],
                     [10, 28, 33, 34, 39],
                     [10, 15, 53, 58, 63],
                     [9, 12, 17, 19, 22]
                     ]
    red_numbers = [4, 6, 20, 23, 26]
    return render_template('predictions.html',
                            draw=draw, 
                            white_numbers=white_numbers, 
                            red_numbers=red_numbers
                            )
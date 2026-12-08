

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
              'all-time': [3511, 3586, 7190],
              'six-months': [194, 203, 400],
              'recent-trends': [62, 66, 130]
            }

    sets = {
            'all-time' : [922, 1004, 1055, 1063, 1001, 1043, 1102, 7190],
            'six-months' : [62, 60, 48, 50, 62, 68, 50, 400],
            'recent-trends' : [24, 15, 12, 22, 23, 20, 14, 130]
    }

    winning_hands = {
                     'singles': [237, 10, 2], 'pairs': [746, 40, 13], 
                     'two_pairs': [271, 20, 9], 'three_of_set': [152, 10, 2], 
                     'full_house': [21, 0, 0], 'poker': [11, 0, 0], 'flush': [0, 0, 0]
                     }
    total_winning_hands = sum(values[0] for values in winning_hands.values())
    total_winning_hands_6 = sum(values[1] for values in winning_hands.values())
    total_winning_hands_recent = sum(values[2] for values in winning_hands.values())

    pair_count = {
                  1: [89, 8, 3], 10: [96, 4, 0], 20: [122, 2, 1], 30: [112, 5, 3], 
                  40: [95, 7, 1], 50: [112, 10, 4], 60: [119, 4, 1]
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
              'all-time': [711, 727, 1438],
              'six-months': [41, 39, 80], 
              'recent-trends': [10, 16, 26]
            }

    sets = {
            'all-time' : [508, 521, 409, 1438],
            'six-months' : [29, 31, 20, 80],
            'recent-trends' : [6, 11, 9, 26]
           }

    return render_template('winning_hands_red.html', 
                           splits=splits,
                           sets=sets
                           )

@powerball.route('/trends', methods=['POST', 'GET'])
def trends():
    white_numbers_6 = [
                       5, 6, 11, 9, 7, 6, 4, 7, 7, 4, 
                       3, 4, 7, 8, 6, 8, 8, 6, 6, 3, 
                       7, 2, 5, 4, 6, 6, 3, 4, 8, 5, 
                       4, 6, 4, 5, 3, 7, 5, 8, 3, 6, 
                       5, 7, 4, 12, 7, 3, 3, 8, 7, 10, 
                       6, 1, 6, 6, 8, 6, 8, 9, 8, 6, 
                       5, 3, 3, 6, 6, 4, 5, 6, 6
                    ]

    white_numbers_trends = [
                        5, 1, 4, 4, 2, 1, 2, 3, 2, 0, 
                        1, 1, 3, 0, 2, 1, 1, 3, 3, 0, 
                        1, 1, 2, 1, 1, 1, 1, 2, 2, 0, 
                        2, 3, 2, 4, 2, 3, 2, 3, 1, 1, 
                        2, 3, 2, 5, 3, 1, 1, 3, 2, 3, 
                        6, 0, 1, 1, 1, 3, 3, 2, 0, 3, 
                        1, 1, 0, 1, 0, 1, 1, 3, 3
                    ]

    red_numbers_6 = [
                     2, 5, 6, 3, 3, 1, 4, 1, 4, 3, 
                     2, 3, 4, 5, 2, 2, 4, 2, 4, 5, 
                     2, 3, 6, 1, 3, 0
                    ]

    red_numbers_trends = [
                          1, 1, 0, 1, 1, 0, 1, 0, 1, 0, 
                          1, 2, 1, 0, 1, 1, 2, 0, 3, 2, 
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
                     7.01, 7.66, 7.95, 7.32, 6.58, 7.66, 6.51, 6.86, 6.74, 6.77, 
                     7.05, 7.10, 5.45, 6.39, 6.93, 7.95, 7.42, 7.50, 7.45, 6.98, 
                     9.08, 6.50, 8.55, 6.85, 6.92, 5.54, 8.13, 8.03, 6.63, 7.54, 
                     7.71, 8.43, 7.84, 5.81, 6.10, 8.41, 8.10, 6.31, 7.18, 7.48, 
                     6.86, 6.83, 7.22, 7.85, 7.67, 5.40, 7.93, 6.19, 6.09, 7.12, 
                     7.08, 7.65, 7.91, 7.24, 6.76, 7.28, 7.63, 7.16, 7.54, 6.85, 
                     8.51, 8.43, 8.02, 8.88, 6.65, 7.26, 6.89, 6.99, 7.69
                ]
    red_numbers = [
                   4.16, 4.03, 3.93, 4.63, 4.15, 3.37, 3.34, 2.95, 4.05, 3.48, 
                   3.51, 3.67, 3.97, 4.87, 3.23, 2.97, 3.38, 4.17, 3.63, 4.09, 
                   4.54, 3.55, 3.81, 4.63, 4.23, 3.66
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
                     [5, 27, 32, 40, 69],
                     [8, 12, 31, 60, 62],
                     [8, 24, 26, 49, 53],
                     [10, 30, 32, 36, 46],
                     [7, 14, 19, 37, 44]
                     ]
    red_numbers = [5, 6, 12, 14, 23]
    return render_template('predictions.html',
                            draw=draw, 
                            white_numbers=white_numbers, 
                            red_numbers=red_numbers
                            )
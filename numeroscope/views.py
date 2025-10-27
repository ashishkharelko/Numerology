from django.shortcuts import render
from datetime import datetime
from .forms import NumerologyForm
from itertools import permutations
from .models import Numeroscope
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404

def sum_to_single_digit(n):
    if n < 10:
        return n
    else:
        return sum_to_single_digit(sum(int(d) for d in str(n)))

def date_to_single_digit(date_str):
    digits = [int(ch) for ch in date_str if ch.isdigit()]
    initial_sum = sum(digits)
    return sum_to_single_digit(initial_sum)

# Planet and combination dictionaries
planets = {1: "Sun", 2: "Moon", 3: "Jup", 4: "Rah", 5: "Mer", 6: "Ven", 7: "Ket", 8: "Sat", 9: "Mar"}
combinations = {
    "31": "Strong, Bold Decision, Knowledgeable, Management Skill",
    "19": "Very Good : get what you want, Leader, high status, Confident, Energetic, Name Fame",
    "62": "Bad for students : Love, care, beauty, Female's differences with MIL, Male's 2 marriage/extra marital affair, Urinary issues, Joing/muscle/knee/back pain, problem in profession",
    "17": "Good : Solid contacts, help from govt, politicians, healers, No problem in money, work from home/MNC, MLM",
    "14": "Most Troublesome : Bank issue, Loan liability, Legal notice, health issue, accidents,surgeries,bone related issues, Hard Work",
    "15" : "Very Good (Budh Aditya Yog): Father/family ki popularity because of you, good for communication, commission, brokeraage, trader",
    "16" : "Troublesome : Spouse health issue, married life issue / delay marriage, job loss , instability in career, less income  ",
    "18" : "Troublesome : Spouse health/ govt related issues, frequently change in job, Father-son misunderstanding, Early loss of father, bad health of father",
    "23": "Neutral : win over enemies, delay in parenting ",
    "24" : "Negative/Neutral : Depression, Negative thoughts, Moody, suicidal tendancies,plans fails most of time, ",
    "25" : "Very good : Interested in Occult, can be in medical field, Blessed with magical powers, healing in hand, success through Air-travel" ,
    "27" : "NEGATIVE",
    "28" : "Vish Yoga - Partnership not suitable, depression,Anxiety, Mood Swings,  Good money if good karma,inferious/competitive feelig, medical expenses, damping/leakage, can't enjoy life even with money",
    "29" : "Very Good (Laxmi dhan yog) :  good amount self-earned money, egoistic, involvement with money (bank/accounts/finance/insurance)",
    "34" : "Probematic : Breathing issues, child away from parents, heart disease, paralysis (self or family), leg shivering, less confidence,stubborn",
    "35" : "Good/Neutral : Intelligent, wise,Stay away from first house/native land to be successful, Good Economic Condition but Liquid money issues may arise, Need money management (good for service person, not for business)",
    "36": "Situational Good : Super Intelligent, Religious, Principle oriented, social,Barrier in Education, attraction, good knowledge but lack of presentation, self respect on TOP",
    "37" : "Very Good - Top in ur field, Financial support, good for education, good for occult/research",
    "38" : "Good : Property sales beneficial, Councellor, astrologer, High Moral values",
    "39" : "Good : Itelligent, active, energetic, Dual nature, social service/NGO, Engineering/technical field",
    "45": "Negative (Hospitalization Yoga) : Sister/daughter health issue,Litigation, manipulation, Scam, Cheating,Frauds ",
    "46" : "Negative for kids : Skin disease, extra-marital affair, Intercaste marriage, UTI in female",
    "47" : "Good : Clever, Service Provider, Strong will power, honest, Jugaadu",
    "48": "Dangerous Combination : Sudden loss, court trouble, accident, tragedy, Blood related issue, Chronic/incurable Disease",
    "49" : "Neutral : Criminal mninded, does risky job, success with hard work, Dabang in nature",
    "56" : "Neutral : Hesitate to ask own money, Shy, Ghar ke aas-pass big landmark, Intelligent",
    "75": "Very Good : Good Communication/writing Skill, Mysterious things lover, good advisor",
    "67": "Situational Good : Love Marriage, Good for single persons life,  Artist, Luxury, Disturbed Married Life",
    "58" : "Negative/Neutral : stuck money, calculative mind, talks about lakhs/crores  ",
    "95": "Good : Straigt forward, Physically active, Science/Commerce stream, Good technical knowledge",
    "68" :"Negative : Eye/chest/breast problem, Surgical health problem, Suitable for Surgeon/doctor/medical staff, ",
    "69" : "Good : Creative mind like Chacha chowdhary, Choreographer, good management skill/planner, Spiritual Healer, Positive Opposite sex involvement",
    "78": "Good : Idealistic, loves tradition, solves any problem with will power,Spiritual, loneliness lover",
    "79" : "Neutral : Success after separation from father",
    "89" : "Good : Logical arguements, Chronic disease in later age, Astrologer/Consultant,Service Provide, Advocate,Broker",
    "111":"Beneficial",
    "333":"Beneficial",
    "555":"Beneficial",
    "666":"Beneficial",
    "999":"Beneficial",
    "137":"Good",
    "11" : "Best : Leadership, authority, confidence, best communication skill",
    "22": "Negative : No intuition, mood swings, artist,poet,emotional",
    "33": "Best for knowledge,education,family/social life, growth, respect",
    "44" : "Never : Hardwork, confusion, delay, Problematic",
    "55" : "Best for communication, money flow, business",
    "66" : "Best for luxury, comfort, richness, travel, love life, romance",
    "77":" Never",
    "88":"Never",
    "99":"Best for spirituality, wisdom, research, knowledge, education, teaching",
}

def sum_to_single_digit(n):
    if n < 10:
        return n
    else:
        return sum_to_single_digit(sum(int(d) for d in str(n)))

def date_to_single_digit(date_str):
    digits = [int(ch) for ch in date_str if ch.isdigit()]
    initial_sum = sum(digits)
    return sum_to_single_digit(initial_sum)


def validate_and_sum_numbers(input_str):
    numbers = [n.strip() for n in input_str.split(",") if n.strip()]
    favorable = {37, 46, 55, 64, 21, 30, 39, 66, 23, 32, 41, 50, 33, 24, 42, 51}
    unfavorable = {20, 28, 48, 34, 43, 61, 16, 52, 70, 40, 49, 54, 45, 31, 44, 13, 11, 71, 76, 80, 8, 62, 26, 18, 81, 90, 9}
    results = []

    def overlap(a_start, a_end, b_start, b_end):
        return max(a_start, b_start) < min(a_end, b_end)

    # Validate and process each number
    for num in numbers:
        if not num.isdigit() or len(num) != 10:
            results.append({
                'number': num,
                'error': f"'{num}' is not a valid 10-digit number.",
                'valid': False
            })
            continue

        # Calculate sums
        compound_sum = sum(int(d) for d in num)
        final_sum = compound_sum
        while final_sum > 9:
            final_sum = sum(int(d) for d in str(final_sum))

        # Determine marker
        marker = "✅" if compound_sum in favorable else "❌" if compound_sum in unfavorable else ""

        # Find combinations
        n = len(num)
        matches = []
        seen_canonicals = set()  # Track canonicals per position to avoid duplicates
        for i in range(n):
            seen_canonicals.clear()  # Reset for each position
            # 2-digit combinations
            if i + 2 <= n:
                s2 = num[i:i+2]
                for cand in {s2, s2[::-1]}:
                    canonical = cand if cand in combinations else cand[::-1] if cand[::-1] in combinations else None
                    if canonical and canonical not in seen_canonicals:
                        matches.append((i, i+2, s2, canonical))
                        seen_canonicals.add(canonical)
            # 3-digit combinations
            if i + 3 <= n:
                s3 = num[i:i+3]
                for p in set(permutations(s3)):
                    cand = "".join(p)
                    canonical = cand if cand in combinations else cand[::-1] if cand[::-1] in combinations else None
                    if canonical and canonical not in seen_canonicals:
                        matches.append((i, i+3, cand, canonical))
                        seen_canonicals.add(canonical)

        # Separate 3-digit and 2-digit matches
        three_digit_matches = [m for m in matches if m[1] - m[0] == 3]
        two_digit_matches = [m for m in matches if m[1] - m[0] == 2]

        # Greedily select non-overlapping 3-digit matches first
        used_three = []
        i = 0
        while i < n:
            three_starts = [m for m in three_digit_matches if m[0] == i]
            if three_starts:
                best_three = max(three_starts, key=lambda x: x[1] - x[0])  # Longest (all len=3 here)
                used_three.append(best_three)
                i = best_three[1]
            else:
                i += 1

        # Select non-overlapping 2-digit matches in remaining gaps
        used_two = []
        for m in two_digit_matches:
            if not any(overlap(m[0], m[1], u[0], u[1]) for u in used_three):
                used_two.append(m)

        # Combine matches, sorted by start position
        used = sorted(used_three + used_two, key=lambda x: x[0])

        # Build highlighted string
        i = 0
        parts = []
        for m in used:
            start, end = m[0], m[1]
            if i < start:
                parts.append(num[i:start])
            parts.append(f"[{m[2]}]")  # Use matched sequence (cand), not num[start:end]
            i = end
        if i < n:
            parts.append(num[i:])
        highlighted = "".join(parts)

        # Format combination details
        combination_details = []
        for m in used:
            actual, canonical = m[2], m[3]
            pnames = "-".join(planets[int(d)] for d in canonical)
            combination_details.append({
                'sequence': actual,
                'planets': pnames,
                'meaning': combinations[canonical]
            })

        results.append({
            'number': num,
            'highlighted': highlighted,
            'compound_sum': compound_sum,
            'final_sum': final_sum,
            'marker': marker,
            'combinations': combination_details,
            'valid': True
        })

    return results

def calculate_numerology(data):
    name = data['name'].lower().replace(' ', '') if data['name'] else ''
    # Handle dob as either string or datetime.date
    if isinstance(data['dob'], str):
        dob = datetime.strptime(data['dob'], '%Y-%m-%d').date()
    else:  # Assume it's already a datetime.date object
        dob = data['dob']
    gender = data['gender']
    mobile = data.get('mobile', '')

    # Primary Number (Life Path Number) - Sum of day digits
    primary_steps = []
    day_digits = [int(d) for d in str(dob.day)]
    primary_steps.append({
        'step': 'Day Digits',
        'description': f"Digits of day ({dob.day}): {' + '.join(str(d) for d in day_digits)}",
        'result': sum(day_digits)
    })
    primary_sum = sum(day_digits)
    if primary_sum > 9:
        reduction_steps = []
        current_sum = primary_sum
        while current_sum > 9:
            digits = [int(d) for d in str(current_sum)]
            reduction_steps.append(f"{' + '.join(str(d) for d in digits)} = {sum(digits)}")
            current_sum = sum(digits)
        primary_steps.append({
            'step': 'Reduction',
            'description': ' → '.join(reduction_steps),
            'result': current_sum
        })
    else:
        primary_steps.append({
            'step': 'Reduction',
            'description': 'No reduction needed (single digit)',
            'result': primary_sum
        })
    primary_number = sum_to_single_digit(dob.day)

    # Check if primary_number should be included in the Lo Shu Grid
    excluded_days = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20]
    primary_in_grid = dob.day not in excluded_days

    # Secondary Number (Conductor Number) - Sum of all DOB digits
    secondary_steps = []
    dob_digits = ''.join([c for c in str(dob) if c.isdigit()])
    secondary_digits = [int(d) for d in dob_digits]
    secondary_steps.append({
        'step': 'DOB Digits',
        'description': f"Digits of DOB ({dob.strftime('%Y-%m-%d')}): {' + '.join(str(d) for d in secondary_digits)}",
        'result': sum(secondary_digits)
    })
    secondary_sum = sum(secondary_digits)
    if secondary_sum > 9:
        reduction_steps = []
        current_sum = secondary_sum
        while current_sum > 9:
            digits = [int(d) for d in str(current_sum)]
            reduction_steps.append(f"{' + '.join(str(d) for d in digits)} = {sum(digits)}")
            current_sum = sum(digits)
        secondary_steps.append({
            'step': 'Reduction',
            'description': ' → '.join(reduction_steps),
            'result': current_sum
        })
    else:
        secondary_steps.append({
            'step': 'Reduction',
            'description': 'No reduction needed (single digit)',
            'result': secondary_sum
        })
    secondary_number = date_to_single_digit(str(dob))

    # Destiny Number (All letters in name)
    chaldean_values = {
        'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5, 'f': 8, 'g': 3, 'h': 5, 'i': 1,
        'j': 1, 'k': 2, 'l': 3, 'm': 4, 'n': 5, 'o': 7, 'p': 8, 'q': 1, 'r': 2,
        's': 3, 't': 4, 'u': 6, 'v': 6, 'w': 6, 'x': 5, 'y': 1, 'z': 7
    }
    destiny_steps = []
    if name:
        letter_values = [(c, chaldean_values.get(c, 0)) for c in name if c.isalpha()]
        destiny_steps.append({
            'step': 'Letter Values',
            'description': ' + '.join([f'{c.upper()}={v}' for c, v in letter_values]) or 'No valid letters',
            'result': ''
        })
        destiny_sum = sum(v for _, v in letter_values)
        destiny_steps.append({
            'step': 'Initial Sum',
            'description': f"Sum of letter values: {destiny_sum}",
            'result': destiny_sum
        })
        current_sum = destiny_sum
        reduction_steps = []
        while current_sum > 9: #and current_sum not in [11, 22]:
            digits = [int(d) for d in str(current_sum)]
            reduction_steps.append(f"{' + '.join(str(d) for d in digits)} = {sum(digits)}")
            current_sum = sum(digits)
        if reduction_steps:
            destiny_steps.append({
                'step': 'Reduction',
                'description': ' → '.join(reduction_steps),
                'result': current_sum
            })
        else:
            destiny_steps.append({
                'step': 'Reduction',
                'description': 'No reduction needed (single digit or master number)',
                'result': current_sum
            })
        destiny_number = current_sum
    else:
        destiny_steps.append({
            'step': 'No Name Provided',
            'description': 'No name provided, so destiny number is 0',
            'result': 0
        })
        destiny_number = 0

    # Kua Number
    kua_steps = []
    year = dob.year
    year_digits = [int(d) for d in str(year)]
    kua_steps.append({
        'step': 'Year Digits',
        'description': f"Digits of year ({year}): {' + '.join(str(d) for d in year_digits)}",
        'result': sum(year_digits)
    })
    year_sum = sum(year_digits)
    if year_sum > 9:
        reduction_steps = []
        current_sum = year_sum
        while current_sum > 9:
            digits = [int(d) for d in str(current_sum)]
            reduction_steps.append(f"{' + '.join(str(d) for d in digits)} = {sum(digits)}")
            current_sum = sum(digits)
        kua_steps.append({
            'step': 'Reduction',
            'description': ' → '.join(reduction_steps),
            'result': current_sum
        })
    else:
        kua_steps.append({
            'step': 'Reduction',
            'description': 'No reduction needed (single digit)',
            'result': year_sum
        })
    year_single_digit = current_sum if year_sum > 9 else year_sum
    if gender == 'M':
        kua = 11 - year_single_digit
        kua_steps.append({
            'step': 'Kua Calculation (Male)',
            'description': f"11 - {year_single_digit} = {kua}",
            'result': kua
        })
        if kua > 9:
            digits = [int(d) for d in str(kua)]
            kua = sum_to_single_digit(kua)
            kua_steps.append({
                'step': 'Final Reduction (Male)',
                'description': f"{' + '.join(str(d) for d in digits)} = {kua}",
                'result': kua
            })
    else:
        kua = year_single_digit + 4
        kua_steps.append({
            'step': 'Kua Calculation (Female)',
            'description': f"{year_single_digit} + 4 = {kua}",
            'result': kua
        })
        if kua > 9:
            digits = [int(d) for d in str(kua)]
            kua = sum_to_single_digit(kua)
            kua_steps.append({
                'step': 'Final Reduction (Female)',
                'description': f"{' + '.join(str(d) for d in digits)} = {kua}",
                'result': kua
            })

    # Digit counts for Lo Shu Grid (1-9 only)
    digit_count = [0] * 10
    for d in dob_digits:
        digit_count[int(d)] += 1
    loshu_counts = [digit_count[i] for i in [4, 9, 2, 3, 5, 7, 8, 1, 6]]

    # Create initial grid with repeated digits
    loshu_grid = [
        [str(i) * c if c > 0 else "" for i, c in zip([4, 9, 2], loshu_counts[0:3])],
        [str(i) * c if c > 0 else "" for i, c in zip([3, 5, 7], loshu_counts[3:6])],
        [str(i) * c if c > 0 else "" for i, c in zip([8, 1, 6], loshu_counts[6:9])]
    ]

    # Map numbers to their positions in the Lo Shu Grid
    position_map = {
        # First Row
        4: [0, 0],          9: [0, 1],              2: [0, 2],
        # Second Row 
        3: [1, 0],          5: [1, 1],              7: [1, 2],
        # Third Row 
        8: [2, 0],          1: [2, 1],              6: [2, 2]
    }

    # Conditionally add primary_number to the grid
    if primary_in_grid and primary_number in position_map:
        row, col = position_map[primary_number]
        if loshu_grid[row][col]:
            loshu_grid[row][col] += str(primary_number)
        else:
            loshu_grid[row][col] = str(primary_number)

    # Add secondary_number and kua_number to their respective positions
    if secondary_number in position_map:
        row, col = position_map[secondary_number]
        if loshu_grid[row][col]:
            loshu_grid[row][col] += str(secondary_number)
        else:
            loshu_grid[row][col] = str(secondary_number)
    if kua in position_map:
        row, col = position_map[kua]
        if loshu_grid[row][col]:
            loshu_grid[row][col] += str(kua)
        else:
            loshu_grid[row][col] = str(kua)

    missing_numbers = [i for i in range(1, 10) if digit_count[i] == 0 and i != secondary_number and i != kua and (i != primary_number if primary_in_grid else True)]
    number_positions = {
        'primary': [position_map[primary_number][0], position_map[primary_number][1]] if primary_in_grid and primary_number in position_map else None,
        'secondary': [position_map[secondary_number][0], position_map[secondary_number][1]] if secondary_number in position_map else None,
        'kua': [position_map[kua][0], position_map[kua][1]] if kua in position_map else None
    }

    # Count occurrences of each number (1-9) in the Lo Shu Grid
    number_counts = {str(i): 0 for i in range(1, 10)}
    for row in loshu_grid:
        for cell in row:
            for digit in cell:
                if digit in number_counts:
                    number_counts[digit] += 1

    # Filter numbers that appear more than 2 times
    repetitive_numbers = {int(num): count for num, count in number_counts.items() if count > 1}

    # Extract columns for plane calculations
    col0 = ''.join([loshu_grid[i][0] for i in range(3)])
    col1 = ''.join([loshu_grid[i][1] for i in range(3)])
    col2 = ''.join([loshu_grid[i][2] for i in range(3)])

    # Mobile number analysis
    mobile_results = validate_and_sum_numbers(mobile) if mobile else []

    return {
        'primary_number': primary_number,
        'secondary_number': secondary_number,
        'kua_number': kua,
        'loshu_grid': loshu_grid,
        'destiny_number': destiny_number,
        'missing_numbers': missing_numbers,
        'name': data['name'] if data['name'] else 'Not provided',
        'dob': dob.strftime('%d-%m-%Y'),
        'gender': 'Male' if gender == 'M' else 'Female',
        'grid_col0': col0,
        'grid_col1': col1,
        'grid_col2': col2,
        'number_positions': number_positions,
        'repetitive_numbers': repetitive_numbers,
        'primary_steps': primary_steps,
        'secondary_steps': secondary_steps,
        'destiny_steps': destiny_steps,
        'kua_steps': kua_steps,
        'primary_in_grid': primary_in_grid,  # Flag to indicate if primary_number is in grid
        'mobile_results': mobile_results
    }

# def index(request):
#     if request.method == 'POST':
#         form = NumerologyForm(request.POST)
#         if form.is_valid():
#             result = calculate_numerology(form.cleaned_data)
#             return render(request, 'numerology/result.html', {'result': result})
#     else:
#         form = NumerologyForm()
#     return render(request, 'numerology/loshu.html', {'form': form})

def index(request):
    if request.method == 'POST':
        form = NumerologyForm(request.POST)
        if form.is_valid():
            # Save to Numeroscope model
            numeroscope = Numeroscope(
                user=request.user if request.user.is_authenticated else None,
                username=request.user.name if request.user.is_authenticated else "Anonymous User",
                name=form.cleaned_data['name'],
                dob=form.cleaned_data['dob'],
                gender=form.cleaned_data['gender'],
                mobile=form.cleaned_data['mobile']
            )
            numeroscope.save()
            result = calculate_numerology(form.cleaned_data)
            return render(request, 'numeroscope/result.html', {'result': result})
    else:
        form = NumerologyForm()
    return render(request, 'numeroscope/loshu.html', {'form': form})

# @login_required
def saved_numeroscopes(request):
    if request.user.is_authenticated:
        if request.user.name=='Ashish Khare':
            numeroscopes = Numeroscope.objects.all().order_by('-created_at')
        else:    
            numeroscopes = Numeroscope.objects.filter(user=request.user).order_by('-created_at')
    else:
        numeroscopes = Numeroscope.objects.filter(username='Anonymous User').order_by('-created_at')
    return render(request, 'numeroscope/saved_numeroscopes.html', {'numeroscopes': numeroscopes})


def view_numeroscope(request, numeroscope_id):
    if request.user.is_authenticated:
        if request.user.name=='Ashish Khare':
            numeroscope = get_object_or_404(Numeroscope, id=numeroscope_id)
        else:
            numeroscope = get_object_or_404(Numeroscope, id=numeroscope_id, user=request.user)
    else:
        numeroscope = get_object_or_404(Numeroscope, id=numeroscope_id, username='Anonymous User')
    data = {
        'name': numeroscope.name,
        'dob': numeroscope.dob,
        'gender': numeroscope.gender,
        'mobile': numeroscope.mobile
    }
    result = calculate_numerology(data)
    return render(request, 'numeroscope/result.html', {'result': result})
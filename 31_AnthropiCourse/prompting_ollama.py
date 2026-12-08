import json
import concurrent.futures
import re
from textwrap import dedent
from statistics import mean
import requests

OLLAMA_BASE_URL = "http://localhost:11434"
MODEL = "llama3.2:latest"


def add_messages(messages, text, role="user"):
    message = {"role": role, "content": text}
    messages.append(message)


def chat(messages, system=None, temperature=1.0, stop_sequences=[]):
    payload = {
        "model": MODEL,
        "messages": messages,
        "stream": False,
        "options": {
            "temperature": temperature,
            "num_predict": 1000,
        },
    }

    if system:
        payload["messages"].insert(0, {"role": "system", "content": system})

    if stop_sequences:
        payload["options"]["stop"] = stop_sequences

    response = requests.post(f"{OLLAMA_BASE_URL}/api/chat", json=payload)
    response.raise_for_status()
    return response.json()["message"]["content"]


def generate_prompt_evaluation_report(evaluation_results):
    total_tests = len(evaluation_results)
    scores = [result["score"] for result in evaluation_results]
    avg_score = mean(scores) if scores else 0
    max_possible_score = 10
    pass_rate = (
        100 * len([s for s in scores if s >= 7]) / total_tests if total_tests else 0
    )

    html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Prompt Evaluation Report</title>
        <style>
            body {{
                font-family: Arial, sans-serif;
                line-height: 1.6;
                margin: 0;
                padding: 20px;
                color: #333;
            }}
            .header {{
                background-color: #f0f0f0;
                padding: 20px;
                border-radius: 5px;
                margin-bottom: 20px;
            }}
            .summary-stats {{
                display: flex;
                justify-content: space-between;
                flex-wrap: wrap;
                gap: 10px;
            }}
            .stat-box {{
                background-color: #fff;
                border-radius: 5px;
                padding: 15px;
                box-shadow: 0 2px 5px rgba(0,0,0,0.1);
                flex-basis: 30%;
                min-width: 200px;
            }}
            .stat-value {{
                font-size: 24px;
                font-weight: bold;
                margin-top: 5px;
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                margin-top: 20px;
            }}
            th {{
                background-color: #4a4a4a;
                color: white;
                text-align: left;
                padding: 12px;
            }}
            td {{
                padding: 10px;
                border-bottom: 1px solid #ddd;
                vertical-align: top;
            }}
            tr:nth-child(even) {{
                background-color: #f9f9f9;
            }}
            .output-cell {{
                white-space: pre-wrap;
            }}
            .score {{
                font-weight: bold;
                padding: 5px 10px;
                border-radius: 3px;
                display: inline-block;
            }}
            .score-high {{
                background-color: #c8e6c9;
                color: #2e7d32;
            }}
            .score-medium {{
                background-color: #fff9c4;
                color: #f57f17;
            }}
            .score-low {{
                background-color: #ffcdd2;
                color: #c62828;
            }}
            .output {{
                overflow: auto;
                white-space: pre-wrap;
            }}

            .output pre {{
                background-color: #f5f5f5;
                border: 1px solid #ddd;
                border-radius: 4px;
                padding: 10px;
                margin: 0;
                font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
                font-size: 14px;
                line-height: 1.4;
                color: #333;
                box-shadow: inset 0 1px 3px rgba(0, 0, 0, 0.1);
                overflow-x: auto;
                white-space: pre-wrap; 
                word-wrap: break-word; 
            }}

            td {{
                width: 20%;
            }}
            .score-col {{
                width: 80px;
            }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>Prompt Evaluation Report</h1>
            <div class="summary-stats">
                <div class="stat-box">
                    <div>Total Test Cases</div>
                    <div class="stat-value">{total_tests}</div>
                </div>
                <div class="stat-box">
                    <div>Average Score</div>
                    <div class="stat-value">{avg_score:.1f} / {max_possible_score}</div>
                </div>
                <div class="stat-box">
                    <div>Pass Rate (≥7)</div>
                    <div class="stat-value">{pass_rate:.1f}%</div>
                </div>
            </div>
        </div>

        <table>
            <thead>
                <tr>
                    <th>Scenario</th>
                    <th>Prompt Inputs</th>
                    <th>Solution Criteria</th>
                    <th>Output</th>
                    <th>Score</th>
                    <th>Reasoning</th>
                </tr>
            </thead>
            <tbody>
    """

    for result in evaluation_results:
        prompt_inputs_html = "<br>".join(
            [
                f"<strong>{key}:</strong> {value}"
                for key, value in result["test_case"]["prompt_inputs"].items()
            ]
        )

        criteria_string = "<br>• ".join(result["test_case"]["solution_criteria"])

        score = result["score"]
        if score >= 8:
            score_class = "score-high"
        elif score <= 5:
            score_class = "score-low"
        else:
            score_class = "score-medium"

        html += f"""
            <tr>
                <td>{result["test_case"]["scenario"]}</td>
                <td class="prompt-inputs">{prompt_inputs_html}</td>
                <td class="criteria">• {criteria_string}</td>
                <td class="output"><pre>{result["output"]}</pre></td>
                <td class="score-col"><span class="score {score_class}">{score}</span></td>
                <td class="reasoning">{result["reasoning"]}</td>
            </tr>
        """

    html += """
            </tbody>
        </table>
    </body>
    </html>
    """

    return html


class PromptEvaluator:
    def __init__(self, max_concurrent_tasks=3):
        self.max_concurrent_tasks = max_concurrent_tasks

    def render(self, template_string, variables):
        placeholders = re.findall(r"{([^{}]+)}", template_string)

        result = template_string
        for placeholder in placeholders:
            if placeholder in variables:
                result = result.replace(
                    "{" + placeholder + "}", str(variables[placeholder])
                )

        return result.replace("{{", "{").replace("}}", "}")

    def generate_unique_ideas(self, task_description, prompt_inputs_spec, num_cases):
        prompt = """
        Generate {num_cases} unique, diverse ideas for testing a prompt that accomplishes this task:
        
        <task_description>
        {task_description}
        </task_description>

        The prompt will receive the following inputs
        <prompt_inputs>
        {prompt_inputs_spec}
        </prompt_inputs>
        
        Each idea should represent a distinct scenario or example that tests different aspects of the task.
        
        Output Format:
        Provide your response as a structured JSON array where each item is a brief description of the idea.
        
        Example:
        ```json
        [
            "Testing with technical computer science terminology",
            "Testing with medical research findings",
            "Testing with complex mathematical concepts",
            ...
        ]
        ```
        
        Ensure each idea is:
        - Clearly distinct from the others
        - Relevant to the task description
        - Specific enough to guide generation of a full test case
        - Quick to solve without requiring extensive computation or multi-step processing
        - Solvable with no more than 400 tokens of output

        Remember, only generate {num_cases} unique ideas
        """

        system_prompt = "You are a test scenario designer. Output ONLY a valid JSON array of strings. No extra text."

        example_prompt_inputs = ""
        for key, value in prompt_inputs_spec.items():
            val = value.replace("\n", "\\n")
            example_prompt_inputs += f'"{key}": str # {val},'

        rendered_prompt = self.render(
            dedent(prompt),
            {
                "task_description": task_description,
                "num_cases": num_cases,
                "prompt_inputs": example_prompt_inputs,
            },
        )

        messages = []
        add_messages(messages, rendered_prompt, role="user")
        
        for attempt in range(3):
            text = chat(
                messages,
                system=system_prompt,
                temperature=0.7,
            )
            
            json_text = text
            if "```json" in text:
                json_text = text.split("```json")[1].split("```")[0]
            elif "```" in text:
                json_text = text.split("```")[1].split("```")[0]
            
            try:
                ideas = json.loads(json_text.strip())
                if isinstance(ideas, list) and len(ideas) > 0:
                    return ideas[:num_cases]
            except json.JSONDecodeError:
                pass
            print(f"Attempt {attempt+1}: Failed to parse ideas, retrying...")
        
        # Fallback ideas
        return [f"Test case {i+1} for {task_description}" for i in range(num_cases)]

    def generate_test_case(self, task_description, idea, prompt_inputs_spec={}):
        example_prompt_inputs = ""
        for key, value in prompt_inputs_spec.items():
            val = value.replace("\n", "\\n")
            example_prompt_inputs += f'"{key}": "EXAMPLE_VALUE", // {val}\n'

        allowed_keys = ", ".join([f'"{key}"' for key in prompt_inputs_spec.keys()])

        prompt = f"""
        Generate a single detailed test case for a prompt evaluation based on:
        
        Task Description:
        {task_description}
        
        Specific Idea:
        {idea}
        
        Allowed Input Keys (YOU MUST USE EXACTLY THESE KEYS):
        {allowed_keys}
        
        Output Format - Respond ONLY with valid JSON:
        {{
            "prompt_inputs": {{
            {example_prompt_inputs}
            }},
            "solution_criteria": ["criterion 1", "criterion 2", "criterion 3"]
        }}
        
        REQUIREMENTS:
        - Use EXACTLY these keys in prompt_inputs: {allowed_keys}
        - Do NOT add extra keys
        - Include ALL allowed keys
        - Make test case realistic and practical
        - Solution criteria: 1-4 concise, measurable items
        - Criteria must directly match the task requirements
        - No extra fields beyond prompt_inputs and solution_criteria
        """

        system_prompt = "You are a test case creator. Output ONLY valid JSON matching the exact format specified. No extra text."

        rendered_prompt = self.render(
            dedent(prompt),
            {
                "allowed_keys": allowed_keys,
                "task_description": task_description,
                "idea": idea,
                "example_prompt_inputs": example_prompt_inputs,
            },
        )

        messages = []
        add_messages(messages, rendered_prompt, role="user")
        
        # Retry up to 3 times for valid JSON
        for attempt in range(3):
            text = chat(
                messages,
                system=system_prompt,
                temperature=0.3,
            )
            
            # Extract JSON from response
            json_text = text
            if "```json" in text:
                json_text = text.split("```json")[1].split("```")[0]
            elif "```" in text:
                json_text = text.split("```")[1].split("```")[0]
            
            try:
                test_case = json.loads(json_text.strip())
                # Validate required fields
                if "prompt_inputs" in test_case and "solution_criteria" in test_case:
                    test_case["task_description"] = task_description
                    test_case["scenario"] = idea
                    return test_case
                else:
                    print(f"Attempt {attempt+1}: Missing required fields, retrying...")
            except json.JSONDecodeError as e:
                print(f"Attempt {attempt+1}: JSON parse error: {e}, retrying...")
        
        # Fallback: create a basic test case
        print(f"Using fallback test case for: {idea}")
        fallback_inputs = {}
        for key in prompt_inputs_spec.keys():
            fallback_inputs[key] = "sample value"
        return {
            "prompt_inputs": fallback_inputs,
            "solution_criteria": ["Output addresses the task requirements"],
            "task_description": task_description,
            "scenario": idea,
        }

    def generate_dataset(
        self,
        task_description,
        prompt_inputs_spec={},
        num_cases=1,
        output_file="dataset.json",
    ):
        ideas = self.generate_unique_ideas(
            task_description, prompt_inputs_spec, num_cases
        )

        dataset = []
        completed = 0
        total = len(ideas)
        last_reported_percentage = 0

        with concurrent.futures.ThreadPoolExecutor(
            max_workers=self.max_concurrent_tasks
        ) as executor:
            future_to_idea = {
                executor.submit(
                    self.generate_test_case,
                    task_description,
                    idea,
                    prompt_inputs_spec,
                ): idea
                for idea in ideas
            }

            for future in concurrent.futures.as_completed(future_to_idea):
                try:
                    result = future.result()
                    completed += 1
                    current_percentage = int((completed / total) * 100)
                    milestone_percentage = (current_percentage // 20) * 20

                    if milestone_percentage > last_reported_percentage:
                        print(f"Generated {completed}/{total} test cases")
                        last_reported_percentage = milestone_percentage

                    dataset.append(result)
                except Exception as e:
                    print(f"Error generating test case: {e}")

        with open(output_file, "w") as f:
            json.dump(dataset, f, indent=2)

        return dataset

    def grade_output(self, test_case, output, extra_criteria):
        prompt_inputs = ""
        for key, value in test_case["prompt_inputs"].items():
            val = value.replace("\n", "\\n")
            prompt_inputs += f'"{key}":"{val}",\n'

        extra_criteria_section = ""
        if extra_criteria:
            extra_criteria_template = """
            Mandatory Requirements - ANY VIOLATION MEANS AUTOMATIC FAILURE (score of 3 or lower):
            <extra_important_criteria>
            {extra_criteria}
            </extra_important_criteria>
            """
            extra_criteria_section = self.render(
                dedent(extra_criteria_template),
                {"extra_criteria": extra_criteria},
            )

        eval_template = """
        Your task is to evaluate the following AI-generated solution with EXTREME RIGOR.

        Original task description:
        <task_description>
        {task_description}
        </task_description>

        Original task inputs:
        <task_inputs>
        {{ {prompt_inputs} }}
        </task_inputs>

        Solution to Evaluate:
        <solution>
        {output}
        </solution>

        Criteria you should use to evaluate the solution:
        <criteria>
        {solution_criteria}
        </criteria>

        {extra_criteria_section}

        Scoring Guidelines:
        * Score 1-3: Solution fails to meet one or more MANDATORY requirements
        * Score 4-6: Solution meets all mandatory requirements but has significant deficiencies in secondary criteria
        * Score 7-8: Solution meets all mandatory requirements and most secondary criteria, with minor issues
        * Score 9-10: Solution meets all mandatory and secondary criteria

        IMPORTANT SCORING INSTRUCTIONS:
        * Grade the output based ONLY on the listed criteria. Do not add your own extra requirements.
        * If a solution meets all of the mandatory and secondary criteria give it a 10
        * Don't complain that the solution "only" meets the mandatory and secondary criteria. Solutions shouldn't go above and beyond - they should meet the exact listed criteria.
        * ANY violation of a mandatory requirement MUST result in a score of 3 or lower
        * The full 1-10 scale should be utilized - don't hesitate to give low scores when warranted

        Output Format
        Provide your evaluation as a structured JSON object with the following fields, in this specific order:
        - "strengths": An array of 1-3 key strengths
        - "weaknesses": An array of 1-3 key areas for improvement
        - "reasoning": A concise explanation of your overall assessment
        - "score": A number between 1-10

        Respond with JSON. Keep your response concise and direct.
        Example response shape:
        {{
            "strengths": string[],
            "weaknesses": string[],
            "reasoning": string,
            "score": number
        }}
        """

        eval_prompt = self.render(
            dedent(eval_template),
            {
                "task_description": test_case["task_description"],
                "prompt_inputs": prompt_inputs,
                "output": output,
                "solution_criteria": "\n".join(test_case["solution_criteria"]),
                "extra_criteria_section": extra_criteria_section,
            },
        )

        messages = []
        add_messages(messages, eval_prompt, role="user")
        
        for attempt in range(3):
            eval_text = chat(
                messages,
                temperature=0.0,
            )
            
            json_text = eval_text
            if "```json" in eval_text:
                json_text = eval_text.split("```json")[1].split("```")[0]
            elif "```" in eval_text:
                json_text = eval_text.split("```")[1].split("```")[0]
            
            try:
                result = json.loads(json_text.strip())
                if all(k in result for k in ("strengths", "weaknesses", "reasoning", "score")):
                    return result
            except json.JSONDecodeError:
                pass
            print(f"Grading attempt {attempt+1}: parse failed, retrying...")
        
        # Fallback grading
        return {
            "strengths": ["Completed task"],
            "weaknesses": ["Could not evaluate properly"],
            "reasoning": "Fallback grading due to parsing failure",
            "score": 5,
        }

    def run_test_case(self, test_case, run_prompt_function, extra_criteria=None):
        output = run_prompt_function(test_case["prompt_inputs"])

        model_grade = self.grade_output(test_case, output, extra_criteria)
        model_score = model_grade["score"]
        reasoning = model_grade["reasoning"]

        return {
            "output": output,
            "test_case": test_case,
            "score": model_score,
            "reasoning": reasoning,
        }

    def run_evaluation(
        self,
        run_prompt_function,
        dataset_file,
        extra_criteria=None,
        json_output_file="output.json",
        html_output_file="output.html",
    ):
        with open(dataset_file, "r") as f:
            dataset = json.load(f)

        results = []
        completed = 0
        total = len(dataset)
        last_reported_percentage = 0

        with concurrent.futures.ThreadPoolExecutor(
            max_workers=self.max_concurrent_tasks
        ) as executor:
            future_to_test_case = {
                executor.submit(
                    self.run_test_case,
                    test_case,
                    run_prompt_function,
                    extra_criteria,
                ): test_case
                for test_case in dataset
            }

            for future in concurrent.futures.as_completed(future_to_test_case):
                result = future.result()
                completed += 1
                current_percentage = int((completed / total) * 100)
                milestone_percentage = (current_percentage // 20) * 20

                if milestone_percentage > last_reported_percentage:
                    print(f"Graded {completed}/{total} test cases")
                    last_reported_percentage = milestone_percentage
                results.append(result)

        average_score = mean([result["score"] for result in results])
        print(f"Average score: {average_score}")

        with open(json_output_file, "w") as f:
            json.dump(results, f, indent=2)

        html = generate_prompt_evaluation_report(results)
        with open(html_output_file, "w", encoding="utf-8") as f:
            f.write(html)

        return results


if __name__ == "__main__":
    evaluator = PromptEvaluator(max_concurrent_tasks=1)

    dataset = evaluator.generate_dataset(
        task_description="Write a compact, concise 1 day meal plan for a single athlete",
        prompt_inputs_spec={
            "height": "The athlete's height in centimeters",
            "weight": "The athlete's weight in kilograms",
            "goal": "Goal of the athlete",
            "restrictions": "Dietary restrictions of the athlete"
        },
        output_file="dataset.json",
        num_cases=10,
    )

    def run_prompt(prompt_inputs):
        prompt = f"""
        Generate a one-day meal plan for an athlete based on the following inputs:
        
        <athlete_info>
        - Height: {prompt_inputs['height']}
        - Weight: {prompt_inputs['weight']}
        - Goal: {prompt_inputs['goal']}
        - Dietary Restrictions: {prompt_inputs['restrictions']}
        </athlete_info>
        
        <sample_input>
            age: 30
            sex: male
            height: 175 cm
            weight: 70 kg
            goal: weight loss while maintaining muscle mass and athletic performance
            activity_level: high
            training_frequency: 5 days per week
            training_type: strength training and cardiovascular exercise
            dietary_preferences: no specific preferences
            restrictions: none
            allergies: none
            meals_per_day: 5-6
        </sample_input>
        
        <ideal_output>
        # One-Day Athlete Meal Plan

        ## 1. Athlete Profile and Nutrition Strategy

        **Objective:** Reduce body fat while preserving lean muscle mass, supporting athletic performance and promoting recovery.

        **Athlete profile:**
        - Age: 30 years
        - Height: 175 cm
        - Weight: 70 kg
        - Activity: High
        - Training: Strength training and cardiovascular exercise, 5 days per week
        - Dietary restrictions: None

        **Daily nutrition targets (illustrative):**

        | Nutrient | Daily target |
        |---|---:|
        | Energy | 2,314 kcal |
        | Protein | 170 g |
        | Carbohydrates | 260 g |
        | Fat | 66 g |

        The calorie target assumes that an individualized energy assessment has already established an appropriate, moderate calorie deficit.

        Protein intake is prioritized to support muscle maintenance during weight loss. Carbohydrates provide energy for training and recovery, while dietary fats support normal physiological functions.

        ## 2. Daily Meal Plan

        ### Breakfast – Overnight Oats and Greek Yogurt

        - Rolled oats: 60 g
        - Plain low-fat Greek yogurt: 200 g
        - Banana: 100 g
        - Chia seeds: 10 g

        **Estimated nutrition:**
        - Calories: 544 kcal
        - Protein: 35 g
        - Carbohydrates: 65 g
        - Fat: 16 g

        ### Morning Snack – Apple and Cottage Cheese

        - Low-fat cottage cheese: 150 g
        - Medium apple: 150 g

        **Estimated nutrition:**
        - Calories: 243 kcal
        - Protein: 20 g
        - Carbohydrates: 25 g
        - Fat: 7 g

        ### Lunch – Grilled Chicken and Quinoa Bowl

        - Skinless grilled chicken breast: 130 g cooked
        - Quinoa: 180 g cooked
        - Broccoli: 100 g
        - Bell peppers: 100 g
        - Extra virgin olive oil: measured portion

        **Estimated nutrition:**
        - Calories: 642 kcal
        - Protein: 45 g
        - Carbohydrates: 75 g
        - Fat: 18 g

        ### Afternoon Snack – Protein Smoothie

        - Whey protein: 25 g
        - Banana: 100 g
        - Unsweetened almond milk: 200 ml
        - Natural peanut butter: measured portion

        **Estimated nutrition:**
        - Calories: 254 kcal
        - Protein: 20 g
        - Carbohydrates: 30 g
        - Fat: 6 g

        ### Dinner – Salmon with Sweet Potato and Vegetables

        - Grilled salmon: 150 g
        - Baked sweet potato: 180 g
        - Steamed asparagus: 100 g
        - Mixed green salad: 100 g

        **Estimated nutrition:**
        - Calories: 544 kcal
        - Protein: 45 g
        - Carbohydrates: 55 g
        - Fat: 16 g

        ### Evening Snack – Greek Yogurt

        - Plain low-fat Greek yogurt: approximately 75 g

        **Estimated nutrition:**
        - Calories: 87 kcal
        - Protein: 5 g
        - Carbohydrates: 10 g
        - Fat: 3 g

        ## 3. Daily Nutrition Summary

        | Meal | Calories | Protein | Carbs | Fat |
        |---|---:|---:|---:|---:|
        | Breakfast | 544 | 35 g | 65 g | 16 g |
        | Morning snack | 243 | 20 g | 25 g | 7 g |
        | Lunch | 642 | 45 g | 75 g | 18 g |
        | Afternoon snack | 254 | 20 g | 30 g | 6 g |
        | Dinner | 544 | 45 g | 55 g | 16 g |
        | Evening snack | 87 | 5 g | 10 g | 3 g |
        | **Daily total** | **2,314** | **170 g** | **260 g** | **66 g** |

        Macronutrient-derived energy: 2,314 kcal. All figures are estimates and should be verified against the actual ingredients, brands, cooking methods and portion weights. Minor rounding differences are acceptable.

        ## 4. Training and Meal Timing

        - **Before training:** Have a carbohydrate-containing snack, such as a banana, if needed to support training energy.
        - **After training:** Include a protein-rich meal or snack with carbohydrates to support muscle repair and glycogen replenishment.
        - **Meal distribution:** Distribute protein across the day rather than consuming most of it in one meal.
        - **Rest days:** Maintain adequate protein and adjust total energy and carbohydrate intake according to training demands and recovery needs.

        ## 5. Food Substitutions

        The plan can accommodate different food preferences without compromising its nutritional objectives.

        | Food category | Suitable alternatives |
        |---|---|
        | Lean protein | Chicken breast, turkey, lean pork, eggs, tofu, tempeh |
        | Fish | Salmon, trout, sardines, tuna |
        | Dairy | Greek yogurt, cottage cheese, milk, fortified soy alternatives |
        | Carbohydrates | Brown rice, quinoa, oats, potatoes, sweet potatoes |
        | Healthy fats | Avocado, olive oil, walnuts, almonds, chia seeds |

        Substitutions should be adjusted for portion size and nutritional equivalence rather than assuming all foods provide identical calories and macronutrients.

        ## 6. Hydration and Recovery

        - Maintain regular fluid intake throughout the day.
        - Adjust hydration according to exercise duration, environmental temperature and individual sweat losses.
        - Include adequate fruits and vegetables to provide dietary fibre, vitamins and minerals.
        - Prioritize sufficient sleep and recovery between demanding training sessions.
        - Consider electrolyte replacement when prolonged or intense exercise results in substantial sweat losses.

        ## 7. Monitoring and Adjustments

        Evaluate progress using several indicators rather than body weight alone:

        - Weekly average body weight.
        - Training performance and strength progression.
        - Energy levels and recovery.
        - Hunger and dietary adherence.
        - Changes in body composition, where reliably measured.

        If weight loss is excessive, training performance declines or recovery becomes difficult, reassess energy intake and training demands.

        **Professional guidance:** Individual energy and nutrient requirements vary. A registered sports dietitian can help refine calorie targets, assess nutritional adequacy and ensure that weight-management goals do not compromise athletic performance or health.
        </ideal_output>
        
        The meal plan should be compact, concise, and practical, providing clear guidance for the athlete's daily nutrition.
        
        """

        messages = []
        add_messages(messages, prompt, role="user")
        return chat(messages)

    results = evaluator.run_evaluation(
        run_prompt_function=run_prompt,
        dataset_file="dataset.json",
        extra_criteria="""
        The output should include:
        - Daily caloric total
        - Macronutrient breakdown
        - Meals with exact foods, portions, and timing
        """,
    )
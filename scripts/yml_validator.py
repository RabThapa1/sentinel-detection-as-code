from pathlib import Path
import yaml

detection_files = Path('../detections')

for file in detection_files.glob("*.yml"):
    try:
        content = file.read_text()
        try:
            rule = yaml.safe_load(content)
            print(type(rule))
            print(rule["name"])

            required = {'name', 'display_name', 'description', 'severity', 'enabled', 'query', 'query_frequency', 'query_period', 'trigger_operator', 'trigger_threshold', 'tactics'}
            missing = required - rule.keys()

            if missing:
                raise ValueError(f"missing_keys : {missing}")

        except yaml.YAMLError as e:
            print(file + e)

        

    except FileNotFoundError:
        print("File not found")   



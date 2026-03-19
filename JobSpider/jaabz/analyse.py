"""
job_id|details


"""

import json
import os


def del_details(num):
    for i in range(1, num + 1):
        with open(f'jobs_json/jobs_{i}.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
        with open(f'jobs_json/jobs_{i}.json', 'w', encoding='utf-8') as f:
            for job in data:
                del job['details']
            f.write(json.dumps(data, ensure_ascii=False, indent=4))


def get_skills(num, root='networking'):
    d = {}
    for i in range(1, num + 1):
        file_path = os.path.join(root, f'jobs_json/jobs_{i}.json')
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            for job in data:
                skills = job['require']['skills']
                for skill in skills:
                    if skill not in d:
                        d[skill] = 1
                    else:
                        d[skill] += 1

    sorted_dict = dict(sorted(d.items(), key=lambda item: item[1], reverse=True))

    with open('1231.json', 'w', encoding='utf-8') as f:
        json.dump(sorted_dict, f, ensure_ascii=False, indent=4)

    print(sorted_dict)
    return sorted_dict


get_skills(30, 'programming')
get_skills(30)

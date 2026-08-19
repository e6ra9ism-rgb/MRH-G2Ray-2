import re
import json
import os

def parse_readme(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    categories = []

    sections = re.split(r'\n## |\n### ', content)

    for section in sections[1:]: # Skip the intro
        lines = section.strip().split('\n')
        if not lines:
            continue

        cat_name = lines[0].strip()
        current_category = {
            'name': cat_name,
            'items': []
        }

        # Look for markdown tables in the section
        table_lines = [line for line in lines if line.strip().startswith('|') and not line.strip().startswith('|---')]

        if len(table_lines) > 1: # Header and content
            # Skip header row and separator row
            headers = [h.strip() for h in table_lines[0].split('|')[1:-1]]

            for row in table_lines[1:]:
                # If it's a separator line, skip it
                if set(row.replace('|', '').replace('-', '').replace(':', '').replace(' ', '')) == set():
                    continue

                cells = [c.strip() for c in row.split('|')[1:-1]]
                if len(cells) == len(headers):
                    item = dict(zip(headers, cells))

                    # Ensure Name is in item if it wasn't captured
                    if 'Name' not in item and len(headers) > 0:
                        first_col = headers[0]
                        match = re.search(r'\[(.*?)\]\((.*?)\)', item[first_col])
                        if match:
                            item['Name'] = match.group(1)
                            item['Link'] = match.group(2)
                        else:
                            item['Name'] = item[first_col]

                    # Clean up links in the first column usually Repository or Title
                    if 'Repository' in item and 'Link' not in item:
                        match = re.search(r'\[(.*?)\]\((.*?)\)', item['Repository'])
                        if match:
                            item['Name'] = match.group(1)
                            item['Link'] = match.group(2)
                        else:
                            item['Name'] = item['Repository']
                    elif 'Title' in item and 'Link' not in item:
                        match = re.search(r'\[(.*?)\]\((.*?)\)', item['Title'])
                        if match:
                            item['Name'] = match.group(1)
                            item['Link'] = match.group(2)
                        else:
                            item['Name'] = item['Title']

                    # Extract stars if exists
                    if 'Stars' in item:
                        star_match = re.search(r'stars/([^/]+/[^)]+)\)', item['Stars'])
                        if star_match:
                            item['Repo_Path'] = star_match.group(1)
                        else:
                             # Some items have raw values for stars or NA
                             item['Repo_Path'] = item['Stars']

                    current_category['items'].append(item)

        if current_category['items']:
            categories.append(current_category)

    if not os.path.exists('static'):
        os.makedirs('static')
    with open('static/parsed_data.json', 'w', encoding='utf-8') as f:
        json.dump(categories, f, indent=2)

if __name__ == '__main__':
    parse_readme('README.md')

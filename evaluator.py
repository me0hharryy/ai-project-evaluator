import os
import requests
import math
import math

# Use GitHub API Token if available in environment for higher rate limits
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")

def get_headers():
    headers = {"Accept": "application/vnd.github.v3+json"}
    if GITHUB_TOKEN:
        headers["Authorization"] = f"token {GITHUB_TOKEN}"
    return headers

def evaluate_repository(owner, repo):
    """
    Evaluates a given GitHub repository and returns a dictionary of metrics.
    """
    headers = get_headers()
    
    # Fetch Repo Details
    repo_url = f"https://api.github.com/repos/{owner}/{repo}"
    repo_resp = requests.get(repo_url, headers=headers)
    
    if repo_resp.status_code != 200:
        raise Exception(f"Failed to fetch repository data (Status {repo_resp.status_code})")
        
    repo_data = repo_resp.json()
    
    # 2. Fetch Languages (Tech Stack)
    lang_resp = requests.get(repo_data['languages_url'], headers=headers)
    languages = lang_resp.json() if lang_resp.status_code == 200 else {}
    total_bytes = sum(languages.values()) if languages else 1
    lang_breakdown = [{"name": lang, "percentage": round((bytes / total_bytes) * 100, 1)} 
                      for lang, bytes in sorted(languages.items(), key=lambda item: item[1], reverse=True)[:5]]

    # 3. Fetch Recent Commits Data for Activity AND Calendar Graph
    # To get deeper history for the calendar, we request more per_page
    commits_url = f"https://api.github.com/repos/{owner}/{repo}/commits?per_page=100"
    commits_resp = requests.get(commits_url, headers=headers)
    commits_data = commits_resp.json() if commits_resp.status_code == 200 else []
    
    from datetime import datetime, timedelta
    
    recent_authors = set()
    commits_last_30 = 0
    now = datetime.utcnow()
    thirty_days_ago = now - timedelta(days=30)
    
    # Track daily commits for the contribution graph (last 84 days = 12 weeks)
    eighty_four_days_ago = now - timedelta(days=84)
    daily_commits = {}
    
    for c in commits_data:
        if isinstance(c, dict) and 'commit' in c and 'author' in c['commit']:
            author_date_str = c['commit']['author'].get('date')
            if not author_date_str:
                continue
                
            commit_date = datetime.strptime(author_date_str, "%Y-%m-%dT%H:%M:%SZ")
            
            if commit_date >= thirty_days_ago:
                recent_authors.add(c['commit']['author'].get('name', 'Unknown'))
                commits_last_30 += 1
                
            if commit_date >= eighty_four_days_ago:
                day_str = commit_date.strftime("%Y-%m-%d")
                daily_commits[day_str] = daily_commits.get(day_str, 0) + 1
            
    active_contributors = len(recent_authors)
    
    # Format the contribution graph matrix (12 cols x 7 rows)
    contribution_matrix = []
    # Generate array of the last 84 days sequentially
    for i in range(84, -1, -1):
        target_day = now - timedelta(days=i)
        day_str = target_day.strftime("%Y-%m-%d")
        count = daily_commits.get(day_str, 0)
        
        # Determine intensity level (0-4) similar to github
        level = 0
        if count > 0:
            if count <= 2: level = 1
            elif count <= 5: level = 2
            elif count <= 8: level = 3
            else: level = 4
            
        contribution_matrix.append({
            "date": day_str,
            "count": count,
            "level": level
        })

    # 4. Fetch Issue Data (For Resolution Time - Closed Issues)
    issues_url = f"https://api.github.com/repos/{owner}/{repo}/issues?state=closed&per_page=10"
    issues_resp = requests.get(issues_url, headers=headers)
    closed_issues = issues_resp.json() if issues_resp.status_code == 200 else []
    
    avg_resolution_days = 0
    if closed_issues:
        from datetime import datetime
        total_days = 0
        valid_issues = 0
        for issue in closed_issues:
            if 'created_at' in issue and 'closed_at' in issue and issue['closed_at']:
                created = datetime.strptime(issue['created_at'], "%Y-%m-%dT%H:%M:%SZ")
                closed = datetime.strptime(issue['closed_at'], "%Y-%m-%dT%H:%M:%SZ")
                total_days += (closed - created).days
                valid_issues += 1
        if valid_issues > 0:
            avg_resolution_days = round(total_days / valid_issues, 1)

    # Gather basic stats
    stars = repo_data.get("stargazers_count", 0)
    forks = repo_data.get("forks_count", 0)
    open_issues = repo_data.get("open_issues_count", 0)
    primary_language = repo_data.get("language", "Unknown")
    description = repo_data.get("description", "No description provided.")
    updated_at = repo_data.get("updated_at")
    license_info = repo_data.get("license", {})
    license_name = license_info.get("spdx_id", "No License") if license_info else "No License"

    # ==========================================
    # Calculate Advanced Developer Skill Score
    # ==========================================
    score_breakdown = []
    
    # Base configuration points
    base_score = 40
    
    # 1. Complexity factor based on languages
    complex_langs = ['C++', 'Rust', 'C', 'Go', 'Haskell', 'Scala']
    mid_langs = ['Java', 'C#', 'TypeScript', 'Python', 'JavaScript', 'Ruby', 'PHP']
    
    lang_score = 0
    if any(lang['name'] in complex_langs for lang in lang_breakdown):
        lang_score = 25
        score_breakdown.append({"label": "High Code Complexity", "value": "+25"})
    elif any(lang['name'] in mid_langs for lang in lang_breakdown):
        lang_score = 15
        score_breakdown.append({"label": "Standard Code Complexity", "value": "+15"})
    else:
        lang_score = 5
        score_breakdown.append({"label": "Basic Code Complexity", "value": "+5"})
        
    # 2. Community Verification (Stars & Forks)
    community_score = min(20, math.log10(stars + 1) * 4) if stars else 0
    score_breakdown.append({"label": "Community Validation", "value": f"+{int(community_score)}"})
    
    # 3. Collaboration & Maintenance Activity
    collab_score = 0
    if active_contributors > 5:
        collab_score += 10
        score_breakdown.append({"label": "High Collaboration", "value": "+10"})
    elif active_contributors > 1:
        collab_score += 5
        score_breakdown.append({"label": "Active Collaboration", "value": "+5"})
        
    if avg_resolution_days > 0 and avg_resolution_days < 7:
        collab_score += 5
        score_breakdown.append({"label": "Fast Issue Resolution", "value": "+5"})
        
    skill_score = min(100, int(base_score + lang_score + community_score + collab_score))

    # ==========================================
    # Generate Advanced AI Project Summary
    # ==========================================
    ai_summary = f"This project is robustly built primarily using {primary_language}. "
    
    if stars > 5000:
        ai_summary += "It is an industry-standard repository with immense community backing. "
    elif stars > 500:
        ai_summary += "It has a strong and growing user base. "
        
    ai_summary += f"The core focus is: '{description}' "
    
    if commits_last_30 > 10:
        ai_summary += f"The repository is under active development with {commits_last_30} recent commits by {active_contributors} contributors. "
    
    if avg_resolution_days > 0:
        ai_summary += f"Maintainers are responsive, closing issues in approximately {avg_resolution_days} days on average."

    # ==========================================
    # Calculate Detailed Sustainability Prediction
    # ==========================================
    sustainability = "Moderate"
    sust_reason = "Standard maintenance activity detected."
    
    if commits_last_30 > 20 and active_contributors > 2:
        sustainability = "High"
        sust_reason = "Very active development with multiple contributors."
    elif open_issues > stars * 0.5 and open_issues > 20:
        sustainability = "Risky"
        sust_reason = "High volume of open issues relative to project size."
    elif commits_last_30 == 0:
        sustainability = "Deprecated/Stale"
        sust_reason = "No recent commit activity detected."

    return {
        "metadata": {
            "name": repo_data.get("name"),
            "owner": owner,
            "stars": stars,
            "forks": forks,
            "open_issues": open_issues,
            "language": primary_language,
            "updated_at": updated_at,
            "license": license_name,
            "languages": lang_breakdown,
            "commits_last_30": commits_last_30,
            "active_contributors": active_contributors,
            "avg_resolution_days": avg_resolution_days,
            "contribution_matrix": contribution_matrix
        },
        "ai_summary": ai_summary,
        "skill_score": skill_score,
        "score_breakdown": score_breakdown,
        "sustainability_prediction": sustainability,
        "sustainability_reason": sust_reason
    }

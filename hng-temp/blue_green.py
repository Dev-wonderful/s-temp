import requests


score = 1 # for attempting
blue_release_id = None
blue_app_pool = "blue"
green_release_id = None
green_app_pool = "green"

def call_service(service_url):
    blue_service_url =  f"{service_url}:8081"
    green_service_url =  f"{service_url}:8082"
    
    # Call Blue
    response = requests.get(f"{blue_service_url}/version")
    try:
        response.json()
        score += 1
    except ValueError:
        score += -1
        
    # Save Blue release id
    blue_release_id = response.headers.get("X-Release-Id", "unknown")
    if blue_app_pool != response.headers.get("X-App-Pool", "unknown"):
        score += -1
        
    # call Green
    response = requests.get(f"{green_service_url}/version")
    try:
        response.json()
        score += 1
    except ValueError:
        score += -1
        
    # Save Green release id
    green_release_id = response.headers.get("X-Release-Id", "unknown")
    if green_app_pool != response.headers.get("X-App-Pool", "unknown"):
        score += -1
        
    # Call nginx and make 3 consecutive calls to nginx
    for _ in range(5):
        response = requests.get(f"{service_url}/version")
        try:
            response.json()
            score += 1
        except ValueError:
            score += -1
        # validate the active release as blue
        if response.headers.get("X-Release-Id", "unknown") != blue_release_id:
            score += -1
            
    # Trigger a failure in blue
    response = requests.post(f"{blue_service_url}/chaos/start")
    chaos_start = True
    if response.status_code == 200:
        score += 1
    else:
        score += -1
        chaos_start = False
        
    if chaos_start:
        # make 3 consecutive calls to nginx
        for _ in range(5):
            response = requests.get(f"{service_url}/version")
            try:
                response.json()
                score += 1
            except ValueError:
                score += -1
            # validate the active release as green
            if response.headers.get("X-Release-Id", "unknown") != green_release_id:
                score += -1
        
        # Stop the failure in blue
        response = requests.post(f"{blue_service_url}/chaos/stop")
        if response.status_code == 200:
            score += 1
        else:
            score += -1
        
        # make 3 consecutive calls to nginx
        for _ in range(5):
            response = requests.get(f"{service_url}/version")
            try:
                response.json()
                score += 1
            except ValueError:
                score += -1
            # validate the active release as blue
            if response.headers.get("X-Release-Id", "unknown") != blue_release_id:
                score += -1
    final_score = (score / 20) * 10
    return final_score 

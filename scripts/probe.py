import subprocess,concurrent.futures,csv
urls=['https://data.opencity.in/dataset/gba-wards-delimitation-2025','https://data.opencity.in/dataset/?organization=bengaluru-metropolitan-transport-corporation','https://mobilitydatabase.org/feeds/gtfs/mdb-2595','https://www.bmrc.co.in/metro-timings/','https://api.worldpop.org/v3/','https://data.worldpop.org/GIS/Population/Global_2015_2030/R2025A/2025/IND/v1/100m/constrained/ind_pop_2025_CN_100m_R2025A_v1.tif']
def check(u):
 p=subprocess.run(['curl','-LsS','--max-time','12','--range','0-1023','--max-filesize','1000000','-o','/dev/null','-w','%{http_code}',u],capture_output=True,text=True)
 return [u,p.stdout,p.stderr.strip()]
with concurrent.futures.ThreadPoolExecutor(6) as ex,open('logs/http.csv','w') as o:
 w=csv.writer(o);w.writerow(['url','http','error']);w.writerows(ex.map(check,urls))

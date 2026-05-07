import requests
from localsettings import *
import json
import datetime as dt
from PIL import Image
from io import BytesIO
import pandas as pd
import math
import sys
import re
import os
from utils import *

try:
	limit=int(sys.argv[1])
	print(f'pulling the {limit} most recently-completed assignments')
except:
	limit=math.inf

timezone_offset = -4.0  # Barbados
tzinfo = dt.timezone(dt.timedelta(hours=timezone_offset))

c=0
page=1

rca_data_rows=load_dumps()

checkpoint_tempo=100


while True:	

	recently_completed_assignments_page=get_recently_completed_assignments_page(page=page)
	
	print(f"page {page}: {len(recently_completed_assignments_page)} results")
	
	if len(recently_completed_assignments_page)==0:
		break
	for rca in recently_completed_assignments_page:
		
		skip=False
# 		print('-------')
# 		try:
		id=str(rca['id'])
		if id not in rca_data_rows:
			started_at=rca['started_at']
			assigned_at=rca['assigned_at']
			completed_at=rca['completed_at']
			if None not in [started_at,assigned_at,completed_at]:
				started_at=dt.datetime.fromisoformat(rca['started_at'])
				assigned_at=dt.datetime.fromisoformat(rca['assigned_at'])
				completed_at=dt.datetime.fromisoformat(rca['completed_at'])
				completion_day=completed_at.day
				completion_month=completed_at.month
				completion_year=completed_at.year
				assignment_duration=completed_at-assigned_at
				duration_raw=assignment_duration.seconds
	# 			print(duration_raw)
	# 		except:
	# 			print('bad datetime data:',started_at,assigned_at,completed_at)
	# 			assignment_duration=None
	# 			duration_raw=None
	# 			skip=True
			if not skip:
				image_name=rca['target_display']
				image_id=rca['object_id']
				image_obj=get_image_obj(image_id)
				iiif_preview_url=image_obj['iiif_preview_url']
				assignees=get_assignees(rca)
				text_content,annotation_count=get_annotations(image_id)
				word_count=len(text_content.split(" "))
				assignment_type=rca['workflow_type_name']
				c+=1
				print(c,started_at,assignment_duration)
				rca_data_rows[rca['id']]={
					'duration':str(assignment_duration),
					'assignees':assignees,
					'image_name':image_name,
					'iiif_preview_url':iiif_preview_url,
					'text_content':text_content,
					'annotation_count':annotation_count,
					'word_count':word_count,
					'assignment_type':assignment_type,
					'duration_raw':str(duration_raw),
					'assigned_at':str(assigned_at),
					'started_date':str(started_at),
					'completed_at':str(completed_at),
					'completion_day':completion_day,
					'completion_month':completion_month,
					'completion_year':completion_year
				}
				
				if c>limit:
					break
				if c%checkpoint_tempo==0:
					dump_rows(rca_data_rows)
					print(f'saved progress at {c} records')
	# 			print(len(rca_data_rows))
		else:
			print(f'already processed record #{id}')
			
	if c>limit:
		break
	

	page+=1

rca_data_rows=[rca_data_rows[i] for i in rca_data_rows]

df=pd.DataFrame.from_records(rca_data_rows)

df=df.sort_values(by="duration_raw", ascending=True)

df.to_csv("out.csv", index=False)

print(df)


		
		





# 
# 
# 
# 
# 	image_data=get_image_data(iiif_preview_url)
# 	print(image_name)
# 	print(assignment_duration)
# 	if image_data is not None:
# 		print('opening image')
# 		img=Image.open(BytesIO(image_data))
# 		img.show()
# 	else:
# 		print('bad image data response')
# 	exit()




# recent_events=get_recent_events()
# 
# for event in recent_events:
# 	if "Submitted for Review" in event['target_display']:
# 		print(user_name)
# 
# 

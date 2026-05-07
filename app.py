from flask import request,render_template
from markupsafe import escape
from utils import *
import datetime as dt
from flask import Flask
import re

app = Flask(__name__)


@app.route("/", defaults={'page': 1})
@app.route("/<int:page>")
def get_page(page):
	
	recently_completed_assignments_page=get_recently_completed_assignments_page(page=page)
	
	next_uri=recently_completed_assignments_page['next']
	prev_uri=recently_completed_assignments_page['previous']
	
	next_page=uri_to_pagenum(next_uri)
	prev_page=uri_to_pagenum(prev_uri)
	if prev_page is None and next_page==3:
		prev_page=1
	
	rca_data_rows=[]
	for rca in recently_completed_assignments_page['results']:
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
		
		image_name=rca['target_display']
		image_id=rca['object_id']
		image_obj=get_image_obj(image_id)
		iiif_preview_url=image_obj['iiif_preview_url']
		assignees=get_assignees(rca)
		text_content,annotation_count=get_annotations(image_id)
		text_content=re.sub("\\n","<br/>",text_content)
		word_count=len(text_content.split(" "))
		assignment_type=rca['workflow_type_name']
		rca_data_row={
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
		rca_data_rows.append(rca_data_row)
		
	return render_template('index.html',resp={'pages':{'this':page,'next':next_page,'prev':prev_page},'results':rca_data_rows})
import os
import shutil
import xbmcvfs
import xbmcaddon

from logger import *

addon = xbmcaddon.Addon()

src_dir = xbmcvfs.translatePath(
	"special://profile/addon_data/metalchris.localnow.epg")
dst_dir = xbmcvfs.translatePath(
	"special://profile/addon_data/metalchris.buzzfeedtv.epg")	

def copy_userdata_files():
	if not os.path.isdir(src_dir):
		log("LocalNow EPG userdata directory not found", xbmc.LOGINFO)
		return
		
	"""Copy all files from src_dir to dst_dir, creating dst_dir if needed."""
	if not os.path.isdir(dst_dir):
		os.makedirs(dst_dir, exist_ok=True)
	#for fname in os.listdir(src_dir):
	src = os.path.join(src_dir, 'favorites.json')
	if os.path.isfile(src):
		shutil.copy2(src, dst_dir)
		
		favorites_file = os.path.join(dst_dir, 'favorites.json')

		if os.path.isfile(favorites_file):
			with open(favorites_file, 'r') as f:
				data = f.read()

			data = data.replace(
				'metalchris.localnow.epg',
				'metalchris.buzzfeedtv.epg'
			)

			with open(favorites_file, 'w') as f:
				f.write(data)
			
	addon.setSetting(id='first',value='true')
	log(f"LocalNow EPG Favorites Migration Complete",xbmc.LOGINFO)


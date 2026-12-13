import os
import shutil
import xbmcvfs
import xbmcaddon

from logger import *

addon = xbmcaddon.Addon()

src_dir = xbmcvfs.translatePath(
	"special://profile/addon_data/plugin.video.localnow")
dst_dir = xbmcvfs.translatePath(
	"special://profile/addon_data/metalchris.video.buzzfeedtv")	

def copy_userdata_files():
	if not os.path.isdir(src_dir):
		log("LocalNow userdata directory not found", xbmc.LOGINFO)
		return
		
	"""Copy all files from src_dir to dst_dir, creating dst_dir if needed."""
	if not os.path.isdir(dst_dir):
		os.makedirs(dst_dir, exist_ok=True)
	for fname in os.listdir(src_dir):
		src = os.path.join(src_dir, fname)
		if os.path.isfile(src):
			shutil.copy2(src, dst_dir)
			
	addon.setSetting(id='first',value='true')
	log(f"UserData File Migration Complete",xbmc.LOGINFO)


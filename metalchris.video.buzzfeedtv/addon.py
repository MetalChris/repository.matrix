#!/usr/bin/python
#
#
# Written by MetalChris 2026.12.11
# Released under GPL(v2 or later)

import urllib.parse, urllib.error, urllib.request, urllib.error, urllib.parse, xbmc, xbmcplugin, xbmcaddon, xbmcgui, sys, xbmcvfs, re, os
import json
import time
from time import strftime, localtime
import requests
#import inputstreamhelper


today = time.strftime("%Y-%m-%d")


addon_handle = int(sys.argv[1])
xbmcplugin.setContent(addon_handle, 'video')

_addon = xbmcaddon.Addon()
_addon_path = _addon.getAddonInfo('path')
addon_path_profile = xbmcvfs.translatePath(_addon.getAddonInfo('profile'))
selfAddon = xbmcaddon.Addon(id='metalchris.video.buzzfeedtv')
translation = selfAddon.getLocalizedString
addon = xbmcaddon.Addon()
addonname = addon.getAddonInfo('name')
settings = xbmcaddon.Addon(id="metalchris.video.buzzfeedtv")
apiUrl = 'https://buzzfeedtv.com/_next/data/qtV7yILDmnCBIm1lP-ToB/'
apiBase = 'https://buzzfeedtv.com/_next/data/'
baseUrl = 'https://buzzfeedtv.com/'
TylerUrl = 'https://data-store-trans-cdn.api.cms.amdvids.com/live/epg/US/androidtv?program_size=3&dma=623&market=txTyler'
plugin = "BuzzFeed TV"
local_string = xbmcaddon.Addon(id='metalchris.video.buzzfeedtv').getLocalizedString
defaultimage = 'special://home/addons/metalchris.video.buzzfeedtv/resources/media/icon_.png'
defaultfanart = 'special://home/addons/metalchris.video.buzzfeedtv/resources/media/fanart_.jpg'

__resource__   = xbmcvfs.translatePath( os.path.join( _addon_path, 'resources', 'lib' ))#.encode("utf-8") ).decode("utf-8")

sys.path.append(__resource__)

from utilities import *
from file_migrate import *
first = settings.getSetting(id='first')

if first != 'true':
	log(f"FIRST RUN",xbmc.LOGINFO)
	copy_userdata_files()

log_notice = settings.getSetting(id="debug_logging")
if log_notice != 'false':
	log_level = 2
else:
	log_level = 1
log('LOG_NOTICE: ' + str(log_notice),xbmc.LOGDEBUG)

log('TODAY: ' + str(today),xbmc.LOGDEBUG)
log('NOW: ' + str(time.time()),xbmc.LOGDEBUG)
log('UTC Offset: ' + str(-time.timezone),xbmc.LOGDEBUG)

s = requests.Session()


def get_buildID():
	log(('GET BUILD_ID'),xbmc.LOGDEBUG)
	response = s.get(baseUrl)
	log('RESPONSE LENGTH: ' + str(len(response.text)),xbmc.LOGDEBUG)
	jsob = re.compile('application/json">(.+?)</script>').findall(response.text)[0]
	data = json.loads(jsob)
	BUILD_ID = data['buildId']
	log('BUILD_ID: ' + str(BUILD_ID),xbmc.LOGDEBUG)
	return(BUILD_ID)


def get_token():
	log(('GET TOKEN'),xbmc.LOGDEBUG)
	response = s.get(baseUrl)
	log('RESPONSE LENGTH: ' + str(len(response.text)),xbmc.LOGDEBUG)
	jsob = re.compile('application/json">(.+?)</script>').findall(response.text)[0]
	data = json.loads(jsob)
	DSP_TOKEN = data['runtimeConfig']['DSP_TOKEN']
	LN_API_KEY = data['runtimeConfig']['LN_API_KEY']
	BUILD_ID = data['buildId']
	log('BUILD_ID: ' + str(BUILD_ID),xbmc.LOGDEBUG)
	token = str(re.compile('token":"(.+?)"').findall(DSP_TOKEN)[0])
	return(token)


def get_ln(baseUrl):
	log(('GET LOCATION'),xbmc.LOGDEBUG)
	response = s.get(baseUrl)
	log('RESPONSE LENGTH: ' + str(len(response.text)),xbmc.LOGDEBUG)
	jsob = re.compile('application/json">(.+?)</script>').findall(response.text)[0]
	data = json.loads(jsob)
	LN_API_KEY = data['runtimeConfig']['LN_API_KEY']
	log('LN_API_KEY: ' + str(LN_API_KEY),xbmc.LOGDEBUG)
	lnUrl = data['props']['pageProps']['config']['localNow']['geography']['cityEndpointUrl']
	log('LNURL: ' + str(lnUrl),xbmc.LOGDEBUG)
	headers = {'User-Agent': ua, 'X-Api-Key': str(LN_API_KEY)}
	response = s.get(lnUrl, headers=headers)
	log('RESPONSE LENGTH: ' + str(len(response.text)),xbmc.LOGDEBUG)
	data = json.loads(response.text)
	market = data['city']['market']
	log('MARKET: ' + str(market),xbmc.LOGDEBUG)
	pbsMarkets = data['city']['pbsMarkets']
	zipDma = data['city']['zipDma']
	url = 'https://data-store-trans-cdn.api.cms.amdvids.com/live/epg/US/androidtv?program_size=3&dma=' + str(zipDma) + '&market=' + str(market)# + ',' + str(pbsMarkets)
	log('CHANNELS URL: ' + str(url),xbmc.LOGDEBUG)
	main_menu(url)


def main_menu(url):
	addDir2('Saved Items', apiUrl + 'tv-shows', 25, defaultimage, defaultfanart, infoLabels={'plot':''})
	addDir2('Live Channels', url, 1, defaultimage, defaultfanart, infoLabels={'plot':''})
	addDir2('On Demand TV Shows', apiBase
	, 9, defaultimage, defaultfanart, infoLabels={'plot':'Stream unlimited TV shows. Watch action, comedy, drama, romance, and timeless classics from our vast collection on Local Now.'})
	addDir2('On Demand Movies', apiUrl + 'movies.json'
	, 18, defaultimage, defaultfanart, infoLabels={'plot':'Stream unlimited free movies. Watch action, comedy, drama, romance, blockbuster films and more on Local Now.'})


#1
def genres(url):
	log(('GET GENRES'),xbmc.LOGDEBUG)
	response = s.get(url, headers = {'User-Agent': ua})
	log('RESPONSE CODE: ' + str(response.status_code),xbmc.LOGDEBUG)
	data = json.loads(response.text);genres = []
	for count, item in enumerate(data['channels']):
		genre = item['genres'][0]
		if genre not in genres:
			genres.append(genre)
	log('GENRES: ' + str(genres),xbmc.LOGDEBUG)
	for genre in genres:
		title = genre
		streamUrl = 'plugin://metalchris.video.buzzfeedtv?mode=3&url=' + urllib.parse.quote_plus(TylerUrl) + '&name=' + urllib.parse.quote_plus(title)
		li = xbmcgui.ListItem(title)
		li.setInfo(type="Video", infoLabels={"mediatype":"video","title":title})
		li.setArt({'thumb':defaultimage,'fanart':defaultfanart})
		xbmcplugin.addDirectoryItem(handle=addon_handle, url=streamUrl, listitem=li, isFolder=True)
	xbmcplugin.addSortMethod(addon_handle, xbmcplugin.SORT_METHOD_TITLE)
	xbmcplugin.setContent(addon_handle, 'episodes')
	xbmcplugin.endOfDirectory(addon_handle, cacheToDisc=True)

#3
def channels(TylerUrl, name):
	response = s.get(TylerUrl, headers = {'User-Agent': ua})
	log('RESPONSE CODE: ' + str(response.status_code),xbmc.LOGDEBUG)
	data = json.loads(response.text)
	for count, item in enumerate(data['channels']):
		if item['genres'][0] != name:
			continue
		title = str(item['channel_number']) + ' ' + item['name']
		contentType = 'Channel'
		image = item['wallpaper']
		info = item['description']
		onNow = item['program'][0]['program_title']
		description = item['program'][0]['program_description']
		onNext = item['program'][1]['program_title']
		startTime = item['program'][1]['starts_at']
		lN = strftime('%H:%M', localtime(startTime))
		plot = '[B]'+ str(onNow) +'[/B]' + ' ' + str(description) + '\n\n[NEXT @' + str(lN) + '] ' + '[B]'+ str(onNext) +'[/B]'
		videoId = item['video_id']
		slug = item['slug']
		url ='https://data-store-trans-cdn.api.cms.amdvids.com/video/play/' + str(videoId) + '/1920/1080?page_url=https%253A%252F%252Flocalnow.com%252Fchannels%252F' + str(slug) + '&device_devicetype=desktop_web&app_version=0.0.0'
		streamUrl = 'plugin://metalchris.video.buzzfeedtv?mode=6&url=' + urllib.parse.quote_plus(url) + '&name=' + urllib.parse.quote_plus(title)
		li = xbmcgui.ListItem(title)
		li.setProperty('IsPlayable', 'true')
		li.setInfo(type="Video", infoLabels={"mediatype":"video","title":title,'plot':plot})
		li.setArt({'thumb':image,'fanart':image})
		li.addContextMenuItems([('Save Item', 'RunPlugin(%s?mode=78&url=%s&name=%s&data=%s&image=%s&info=%s)' % (sys.argv[0], urllib.parse.quote_plus(url), urllib.parse.quote_plus(item['name']), (contentType), (image), (info)))])
		xbmcplugin.addDirectoryItem(handle=addon_handle, url=streamUrl, listitem=li, isFolder=False)
	xbmcplugin.setContent(addon_handle, 'episodes')
	xbmcplugin.addSortMethod(addon_handle, xbmcplugin.SORT_METHOD_TITLE)
	xbmcplugin.endOfDirectory(addon_handle, cacheToDisc=True)

#6
def get_stream(name,url):
	log(('GET STREAM'),xbmc.LOGDEBUG)
	token = get_token()
	log('TOKEN: ' + str(token),xbmc.LOGDEBUG)
	headers = {'User-Agent': ua, 'X-Access-Token': str(token)}
	response = s.get(url, headers=headers)
	log('RESPONSE CODE: ' + str(response.status_code),xbmc.LOGDEBUG)
	jsob = (str(response.text))
	data = json.loads(jsob)
	stream = data['video_m3u8']
	PLAY(name,stream)

#9
def rails(url):
	BUILD_ID = get_buildID()
	url = apiBase + BUILD_ID + '/shows.json'
	response = s.get(url)
	log('RESPONSE LENGTH: ' + str(len(response.text)),xbmc.LOGDEBUG)
	data = json.loads(response.text)
	for count, item in enumerate(data['pageProps']['page']['rails']):
		title = item['category']['name']
		streamUrl = 'plugin://metalchris.video.buzzfeedtv?mode=12&url=' + urllib.parse.quote_plus(url) + '&name=' + urllib.parse.quote_plus(title)
		li = xbmcgui.ListItem(title)
		li.setInfo(type="Video", infoLabels={"mediatype":"video","title":title})
		li.setArt({'thumb':defaultimage,'fanart':defaultfanart})
		xbmcplugin.addDirectoryItem(handle=addon_handle, url=streamUrl, listitem=li, isFolder=True)
		xbmcplugin.addSortMethod(addon_handle, xbmcplugin.SORT_METHOD_TITLE)
	xbmcplugin.setContent(addon_handle, 'episodes')
	xbmcplugin.endOfDirectory(addon_handle, cacheToDisc=True)

#12
def shows(name,url):
	BUILD_ID = get_buildID()
	response = s.get(url)
	log('RESPONSE LENGTH: ' + str(len(response.text)),xbmc.LOGDEBUG)
	data = json.loads(response.text)
	for count, item in enumerate(data['pageProps']['page']['rails']):
		if item['category']['name'] == name:
			log(('MATCH'),xbmc.LOGDEBUG)
			log(('COUNT: ' + str(count)),xbmc.LOGDEBUG)
			c = count
			for count, item in enumerate(data['pageProps']['page']['rails'][c]['cards']):
				title = item['title']
				slug = item['slug']
				contentType = item['type']
				url = apiBase + BUILD_ID + '/shows/' + slug + '.json'
				#url = apiUrl + 'shows/' + slug + '.json'
				image = item['image']
				streamUrl = 'plugin://metalchris.video.buzzfeedtv?mode=15&url=' + urllib.parse.quote_plus(url) + '&name=' + urllib.parse.quote_plus(name)
				li = xbmcgui.ListItem(title)
				li.setInfo(type="Video", infoLabels={"mediatype":"video","title":title})
				li.setArt({'thumb':image,'fanart':defaultfanart})
				#li.addContextMenuItems([('Show Info', 'RunPlugin(%s?mode=82&url=%s)' % (sys.argv[0], (url)))])
				li.addContextMenuItems([('Show Info', 'RunPlugin(%s?mode=82&url=%s)' % (sys.argv[0], (url))),('Save Item', 'RunPlugin(%s?mode=72&url=%s&name=%s&data=%s&image=%s)' % (sys.argv[0], (url), urllib.parse.quote_plus(title), (contentType[:-1]), (image)))])
				xbmcplugin.addDirectoryItem(handle=addon_handle, url=streamUrl, listitem=li, isFolder=True)
	xbmcplugin.setContent(addon_handle, 'episodes')
	xbmcplugin.endOfDirectory(addon_handle, cacheToDisc=True)


#15
def episodes(name,url):
	url.replace('show/','shows/')
	response = s.get(url)
	log('RESPONSE LENGTH: ' + str(len(response.text)),xbmc.LOGDEBUG)
	#jsob = re.compile('application/json">(.+?)</script>').findall(response.text)[0]
	data = json.loads(response.text)
	total = len(data['pageProps']['page']['pdp']['seasons'])
	log('TOTAL: ' + str(total),xbmc.LOGDEBUG)
	for count, item in enumerate(data['pageProps']['page']['pdp']['seasons']):
		season = str(item['season']['number'])
		log('SEASON: ' + str(season),xbmc.LOGDEBUG)
		for card, episode in enumerate(item['cards']):
			title = str(season) + 'x' + str(episode['episode']) + ' ' + episode['title']
			image = episode['image']
			description = episode['description']
			episodeId = episode['id']
			url ='https://data-store-trans-cdn.api.cms.amdvids.com/video/play/' + str(episodeId) + '/1920/1080?page_url=https%253A%252F%252Flocalnow.com%252Fchannels%252Fthe-war-channel&device_devicetype=desktop_web&app_version=0.0.0'
			streamUrl = 'plugin://metalchris.video.buzzfeedtv?mode=6&url=' + urllib.parse.quote_plus(url) + '&name=' + urllib.parse.quote_plus(title)
			li = xbmcgui.ListItem(title)
			li.setProperty('IsPlayable', 'true')
			li.setInfo(type="Video", infoLabels={"mediatype":"video","title":title,'plot':description})
			li.setArt({'thumb':image,'fanart':image})
			xbmcplugin.addDirectoryItem(handle=addon_handle, url=streamUrl, listitem=li, isFolder=False)
	xbmcplugin.setContent(addon_handle, 'episodes')
	xbmcplugin.addSortMethod(addon_handle, xbmcplugin.SORT_METHOD_TITLE)
	xbmcplugin.endOfDirectory(addon_handle, cacheToDisc=True)


#18
def mcats(name,url):
	BUILD_ID = get_buildID()
	response = s.get(apiBase + BUILD_ID + '/movies.json')
	log('RESPONSE LENGTH: ' + str(len(response.text)),xbmc.LOGDEBUG)
	data = json.loads(response.text);genres = []
	for count, item in enumerate(data['pageProps']['page']['rails']):
		genre = item['category']['name']
		if genre not in genres:
			genres.append(genre)
	log('GENRES: ' + str(genres),xbmc.LOGDEBUG)
	for genre in genres:
		title = genre
		streamUrl = 'plugin://metalchris.video.buzzfeedtv?mode=21&url=' + urllib.parse.quote_plus(url) + '&name=' + urllib.parse.quote_plus(title)
		li = xbmcgui.ListItem(title)
		li.setInfo(type="Video", infoLabels={"mediatype":"video","title":title})
		li.setArt({'thumb':defaultimage,'fanart':defaultfanart})
		xbmcplugin.addDirectoryItem(handle=addon_handle, url=streamUrl, listitem=li, isFolder=True)
	xbmcplugin.addSortMethod(addon_handle, xbmcplugin.SORT_METHOD_TITLE)
	xbmcplugin.setContent(addon_handle, 'episodes')
	xbmcplugin.endOfDirectory(addon_handle, cacheToDisc=True)


#21
def movies(name,url):
	BUILD_ID = get_buildID()
	response = s.get(apiBase + BUILD_ID + '/movies.json')
	log('URL: ' + str(apiBase + BUILD_ID + '/movies.json'),xbmc.LOGDEBUG)
	log('RESPONSE LENGTH: ' + str(len(response.text)),xbmc.LOGDEBUG)
	data = json.loads(response.text)
	for count, item in enumerate(data['pageProps']['page']['rails']):
		if item['category']['name'] == name:
			log(('MATCH'),xbmc.LOGDEBUG)
			log(('COUNT: ' + str(count)),xbmc.LOGDEBUG)
			c = count
			for count, item in enumerate(data['pageProps']['page']['rails'][c]['cards']):
				title = item['title']
				movieId = item['id']
				slug = item['slug']
				contentType = 'Movie'
				#info = item['description']
				url ='https://data-store-trans-cdn.api.cms.amdvids.com/video/play/' + str(movieId) + '/1920/1080?page_url=https%253A%252F%252Flocalnow.com%252Fchannels%252Fthe-war-channel&device_devicetype=desktop_web&app_version=0.0.0'
				image = item['image']
				fanart = image.replace('2x3','16x9')
				streamUrl = 'plugin://metalchris.video.buzzfeedtv?mode=6&url=' + urllib.parse.quote_plus(url) + '&name=' + urllib.parse.quote_plus(name)
				info_url = apiBase + BUILD_ID + '/movies/' + slug + '.json'
				li = xbmcgui.ListItem(title)
				li.setProperty('IsPlayable', 'true')
				li.setInfo(type="Video", infoLabels={"mediatype":"video","title":title})
				li.setArt({'thumb':image,'fanart':fanart})
				#li.addContextMenuItems([('Movie Info', 'RunPlugin(%s?mode=85&url=%s)' % (sys.argv[0], (url)))])
				li.addContextMenuItems([('Movie Info', 'RunPlugin(%s?mode=85&url=%s)' % (sys.argv[0], (info_url))),('Save Item', 'RunPlugin(%s?mode=75&url=%s&name=%s&data=%s&image=%s&info_url=%s)' % (sys.argv[0], urllib.parse.quote_plus(url), urllib.parse.quote_plus(title), (contentType), (image), (info_url)))])
				xbmcplugin.addDirectoryItem(handle=addon_handle, url=streamUrl, listitem=li, isFolder=False)
	xbmcplugin.setContent(addon_handle, 'episodes')
	xbmcplugin.endOfDirectory(addon_handle, cacheToDisc=True)


def get_id(baseUrl):
	log(('GET BUILDID'),xbmc.LOGDEBUG)
	response = s.get(baseUrl)
	log('RESPONSE LENGTH: ' + str(len(response.text)),xbmc.LOGDEBUG)
	jsob = re.compile('application/json">(.+?)</script>').findall(response.text)[0]
	data = json.loads(jsob)
	buildId = data['buildId']
	log('BUILDID: ' + str(buildId),xbmc.LOGDEBUG)
	return(buildId)


#25
def saved_items(name,url):
	start_path = os.path.join(addon_path_profile) # current directory
	log('START_PATH: ' + str(start_path),xbmc.LOGDEBUG)
	for path,dirs,files in os.walk(start_path):
		for filename in files:
			if '.txt' in filename:
				title = urllib.parse.unquote_plus(filename).split('-')[0]
				#log('SAVED ITEM TITLE: ' + str(title),xbmc.LOGDEBUG)
				with open(os.path.join(addon_path_profile, filename), 'r') as f:
					items = f.read()
				info = re.findall(r"'(.*?)'", items)
				url = info[0]
				log('SAVED URL: ' + str(url),xbmc.LOGDEBUG)
				image = info[2]
				sid = ''# info[2].split('/')[8]
				#log('SID: ' + str(sid),xbmc.LOGDEBUG)
				contentType = info[1]
				if (len(info) > 3) and (contentType == 'Channel'):
					item_info = info[3]
					plot = contentType.title() + ' - ' + item_info
				else:
					plot = contentType.title()
				log('CONTENTTYPE: ' + str(contentType),xbmc.LOGDEBUG)
				#plot = contentType.title() + ' - ' + item_info
				if (contentType == 'Movie') or (contentType == 'Channel'):
					mode = 6; folder = False
				#if (contentType == 'shows') or (contentType == 'show'):
				if 'show' in contentType:
					mode = 15; folder = True
				streamUrl = 'plugin://metalchris.video.buzzfeedtv?mode=' + str(mode) + '&url=' + urllib.parse.quote_plus(url) + '&name=' + urllib.parse.quote_plus(sid)# + '&count=' + urllib.parse.quote_plus(str(count))
				li = xbmcgui.ListItem(title)
				if ('Movie' in filename) and (mode == 6):
					url = info[3]
					log('MOVIE: ' + str(contentType),xbmc.LOGDEBUG)
					li.setProperty('IsPlayable', 'true')
					li.addContextMenuItems([('Movie Info', 'RunPlugin(%s?mode=82&url=%s)' % (sys.argv[0], (url))),('Delete Item', 'RunPlugin(%s?mode=88&url=%s&name=%s&data=%s&image=%s)' % (sys.argv[0], urllib.parse.quote_plus(url), urllib.parse.quote_plus(title), (contentType), (image)))])
				if contentType == 'Channel':
					li.setProperty('IsPlayable', 'true')
					li.addContextMenuItems([('Delete Item', 'RunPlugin(%s?mode=88&url=%s&name=%s&data=%s&image=%s)' % (sys.argv[0], urllib.parse.quote_plus(url), urllib.parse.quote_plus(title), (contentType), (image)))])
				if 'show' in contentType:
					li.addContextMenuItems([('Show Info', 'RunPlugin(%s?mode=82&url=%s)' % (sys.argv[0], (url))),('Delete Item', 'RunPlugin(%s?mode=88&url=%s&name=%s&data=%s&image=%s)' % (sys.argv[0], (url), urllib.parse.quote_plus(title), (contentType), (image)))])
				li.setInfo(type="Video", infoLabels={"mediatype":"video","title":title,'plot':plot})
				li.setArt({'thumb':image,'fanart':image})
				## Add Context Item
				#li.addContextMenuItems([('More Info', 'RunPlugin(%s?mode=82&url=%s)' % (sys.argv[0], (url))),('Delete Item', 'RunPlugin(%s?mode=88&url=%s&name=%s&data=%s&image=%s)' % (sys.argv[0], (url), urllib.parse.quote_plus(title), (contentType), (image)))])
				xbmcplugin.addDirectoryItem(handle=addon_handle, url=streamUrl, listitem=li, isFolder=folder)
				xbmcplugin.addSortMethod(addon_handle, xbmcplugin.SORT_METHOD_TITLE)
	#log('INFO 0: ' + str(info[0]),xbmc.LOGDEBUG)
	#log('INFO 1: ' + str(info[1]),xbmc.LOGDEBUG)
	#log('INFO 2: ' + str(info[2]),xbmc.LOGDEBUG)
	xbmcplugin.setContent(addon_handle, 'episodes')
	#if force_views != 'false':
		#xbmc.executebuiltin("Container.SetViewMode("+str(confluence_views[int(settings.getSetting(id="views"))])+")")
	xbmcplugin.addSortMethod(addon_handle, xbmcplugin.SORT_METHOD_TITLE)
	xbmcplugin.endOfDirectory(addon_handle, cacheToDisc=True)


#72
def save_item(url,name,data,image):
	log('SAVE ITEM NAME: ' + str(name),xbmc.LOGDEBUG)
	log('SAVE ITEM: ' + str(url),xbmc.LOGDEBUG)
	log('SAVE ITEM CONTENTTYPE: ' + str(data),xbmc.LOGDEBUG)
	BUILD_ID = get_buildID()
	second = urllib.parse.quote_plus(url.split('/',7)[-1])
	log('SECOND: ' + str(second),xbmc.LOGDEBUG)
	#infoUrl = apiBase + '/' + BUILD_ID + '/' + data + '/' + second
	infoUrl = apiBase + BUILD_ID + '/' + data + 's/' + second
	log('INFOURL: ' + str(infoUrl),xbmc.LOGDEBUG)
	file_name = urllib.parse.quote_plus(name) + '-' + data + '.txt'
	with open(os.path.join(addon_path_profile, file_name), "w") as text_file:
		text_file.write(f"{infoUrl,data,image}")
	xbmcgui.Dialog().notification(addonname, name + ' Saved', defaultimage, time=3000, sound=False)
	sys.exit()


#75
def save_movie(url,name,data,image,info_url):
	log('SAVE ITEM NAME: ' + str(name),xbmc.LOGDEBUG)
	log('SAVE ITEM: ' + str(url),xbmc.LOGDEBUG)
	log('SAVE ITEM CONTENTTYPE: ' + str(data),xbmc.LOGDEBUG)
	BUILD_ID = get_buildID()
	#second = urllib.parse.quote_plus(url.split('/',7)[-1])
	#log('SECOND: ' + str(second),xbmc.LOGDEBUG)
	#infoUrl = apiBase + '/' + BUILD_ID + '/' + data + '/' + second
	#log('INFOURL: ' + str(infoUrl),xbmc.LOGDEBUG)
	file_name = urllib.parse.quote_plus(name) + '-' + data + '.txt'
	with open(os.path.join(addon_path_profile, file_name), "w") as text_file:
		text_file.write(f"{url,data,image,info_url}")
	xbmcgui.Dialog().notification(addonname, name + ' Saved', defaultimage, time=3000, sound=False)
	sys.exit()


#78
def save_channel(url,name,data,image,info):
	log('SAVE ITEM NAME: ' + str(name),xbmc.LOGDEBUG)
	log('SAVE ITEM: ' + str(url),xbmc.LOGDEBUG)
	log('SAVE ITEM CONTENTTYPE: ' + str(data),xbmc.LOGDEBUG)
	log('SAVE ITEM INFO: ' + str(info),xbmc.LOGDEBUG)
	BUILD_ID = get_buildID()
	#second = urllib.parse.quote_plus(url.split('/',7)[-1])
	#log('SECOND: ' + str(second),xbmc.LOGDEBUG)
	#infoUrl = apiBase + '/' + BUILD_ID + '/' + data + '/' + second
	#log('INFOURL: ' + str(infoUrl),xbmc.LOGDEBUG)
	file_name = urllib.parse.quote_plus(name) + '-' + data + '.txt'
	with open(os.path.join(addon_path_profile, file_name), "w") as text_file:
		text_file.write(f"{url,data,image,info}")
	xbmcgui.Dialog().notification(addonname, name + ' Saved', defaultimage, time=3000, sound=False)
	sys.exit()


#82
def desc(url):
	xbmcgui.Dialog().notification(addonname, 'Fetching Show Info...', defaultimage, time=3000, sound=False)
	log('URL: ' + str(url),xbmc.LOGDEBUG)
	log(('82 GET DESCRIPTION'),xbmc.LOGDEBUG)
	response = s.get(url)
	log('RESPONSE LENGTH: ' + str(len(response.text)),xbmc.LOGDEBUG)
	data = json.loads(response.text)
	description = data['pageProps']['page']['pdp']['description']
	title = data['pageProps']['page']['pdp']['title']
	genres = data['pageProps']['page']['pdp']['genres'];g=[]
	for count, item in enumerate(data['pageProps']['page']['pdp']['genres']):
		genre = (item)
		g.append(genre)
	genres = ", ".join(g)
	actors = data['pageProps']['page']['pdp']['actors'];a=[]
	for count, item in enumerate(data['pageProps']['page']['pdp']['actors']):
		actor = (item)
		a.append(actor)
	actors = ", ".join(a)
	rating = data['pageProps']['page']['pdp']['rating']
	year = data['pageProps']['page']['pdp']['year']
	info = '(' + genres + ') ' + str(description) + '\n\nCast: ' + actors + '\n\nReleased: ' + year + '\n\n' + rating
	log('DESCRIPTION: ' + str(description),xbmc.LOGDEBUG)
	xbmcgui.Dialog().textviewer(title, info)


#85
def info(url):
	xbmcgui.Dialog().notification(addonname, 'Fetching Movie Info...', defaultimage, time=3000, sound=False)
	log('URL: ' + str(url),xbmc.LOGDEBUG)
	log(('85 GET DESCRIPTION'),xbmc.LOGDEBUG)
	response = s.get(url)
	log('RESPONSE LENGTH: ' + str(len(response.text)),xbmc.LOGDEBUG)
	data = json.loads(response.text)
	description = data['pageProps']['page']['pdp']['description']
	title = data['pageProps']['page']['pdp']['title']
	genres = data['pageProps']['page']['pdp']['genres'];g=[]
	for count, item in enumerate(data['pageProps']['page']['pdp']['genres']):
		genre = (item)
		g.append(genre)
	genres = ", ".join(g)
	actors = data['pageProps']['page']['pdp']['actors'];a=[]
	for count, item in enumerate(data['pageProps']['page']['pdp']['actors']):
		actor = (item)
		a.append(actor)
	actors = ", ".join(a)
	rating = data['pageProps']['page']['pdp']['rating']
	year = data['pageProps']['page']['pdp']['year']
	info = '(' + genres + ') ' + str(description) + '\n\nCast: ' + actors + '\n\nReleased: ' + year + '\n\n' + rating
	log('DESCRIPTION: ' + str(description),xbmc.LOGDEBUG)
	xbmcgui.Dialog().textviewer(title, info)


#88
def delete_item(url,name,data,image):
	log('DELETE URL: ' + str(url),xbmc.LOGDEBUG)
	log('DELETE NAME: ' + str(name),xbmc.LOGDEBUG)
	log('DELETE DATA: ' + str(data),xbmc.LOGDEBUG)
	log('DELETE IMAGE: ' + str(image),xbmc.LOGDEBUG)
	yes = xbmcgui.Dialog().yesno(addonname ,'Are you sure you want to delete ' + name + '?  This action cannot be reversed!')
	if not yes:
		log('NOT YES',xbmc.LOGDEBUG)
		sys.exit()
	else:
		log('YES',xbmc.LOGDEBUG)
		file_name = os.path.join(addon_path_profile, urllib.parse.quote_plus(name) + '-' + data + '.txt')
		log('FILE_NAME: ' + str(file_name),xbmc.LOGDEBUG)
		if os.path.exists(os.path.join(addon_path_profile,file_name)):
			os.remove(file_name)
			xbmcgui.Dialog().notification(addonname, name + ' Has been deleted.', defaultimage, time=3000, sound=False)
			xbmc.executebuiltin("Container.Refresh")
			sys.exit()
		else:
			xbmcgui.Dialog().notification(addonname, name.split('--')[0] + ' Already deleted.', defaultimage, time=3000, sound=False)

#91
def channel_info(url):
	log('### SAVED CHANNEL INFO ###',xbmc.LOGDEBUG)
	log(('82 GET DESCRIPTION'),xbmc.LOGDEBUG)
	xbmcgui.Dialog().textviewer(url, mode)
	

#99
def PLAY(name,url):
	listitem = xbmcgui.ListItem(path=url)
	log('### SETRESOLVEDURL ###',xbmc.LOGDEBUG)
	listitem.setProperty('IsPlayable', 'true')
	listitem.setProperty('inputstream', 'inputstream.adaptive')
	listitem.setProperty('inputstream.adaptive.manifest_type', 'hls')
	listitem.setProperty('inputstream.adaptive.stream_headers', f"User-Agent={ua}")
	#listitem.setProperty('inputstream.adaptive.license_type', 'com.widevine.alpha')
	license_url = (
		"https://keyserver.cloudport.amagi.tv/MysteriousWorlds_LocalNow.key"
		"|Referer=https%3A%2F%2Flocalnow.com%2F&User-Agent=Mozilla%2F5.0"
	)
	listitem.setProperty("inputstream.adaptive.license_type", "com.widevine.alpha")
	listitem.setProperty("inputstream.adaptive.license_key", license_url)
	listitem.setContentLookup(False)
	log('### SETRESOLVEDURL ###',xbmc.LOGDEBUG)
	listitem.setProperty('IsPlayable', 'true')
	xbmcplugin.setResolvedUrl(addon_handle, True, listitem)
	log('URL: ' + str(url), xbmc.LOGDEBUG)
	sys.exit()
	xbmcplugin.endOfDirectory(addon_handle)


def get_params():
	param = []
	paramstring = sys.argv[2]
	if len(paramstring) >= 2:
		params = sys.argv[2]
		cleanedparams = params.replace('?', '')
		if (params[len(params) - 1] == '/'):
			params = params[0:len(params) - 2]
		pairsofparams = cleanedparams.split('&')
		param = {}
		for i in range(len(pairsofparams)):
			splitparams = {}
			splitparams = pairsofparams[i].split('=')
			if (len(splitparams)) == 2:
				param[splitparams[0]] = splitparams[1]

	return param

def addDir2(name, url, mode, thumbnail, fanart, infoLabels=True):
	u = sys.argv[0] + "?url=" + urllib.parse.quote_plus(url) + "&mode=" + str(mode) + "&name=" + urllib.parse.quote_plus(name)
	ok = True
	liz = xbmcgui.ListItem(name)
	liz.setInfo(type="Video", infoLabels={"Title": name,})
	liz.setArt({'thumb':thumbnail,'fanart':fanart})
	if url != 'Future':
		liz.setProperty('IsPlayable', 'true')
	else:
		liz.setProperty('IsPlayable', 'false')
	if not fanart:
		fanart=defaultfanart
	liz.setProperty('fanart_image',fanart)
	ok = xbmcplugin.addDirectoryItem(addon_handle, url=u, listitem=liz, isFolder=True)
	return ok

def unescape(s):
	p = htmllib.HTMLParser(None)
	p.save_bgn()
	p.feed(s)
	return p.save_end()


params = get_params()
url = None
name = None
mode = None
slug = None

try:
	url = urllib.parse.unquote_plus(params["url"])
except:
	pass
try:
	info_url = urllib.parse.unquote_plus(params["info_url"])
except:
	pass
try:
	name = urllib.parse.unquote_plus(params["name"])
except:
	pass
try:
	slug = urllib.parse.unquote_plus(params["slug"])
except:
	pass
try:
	item = urllib.parse.unquote_plus(params["item"])
except:
	pass
try:
	info = urllib.parse.unquote_plus(params["info"])
except:
	pass
try:
	data = urllib.parse.unquote_plus(params["data"])
except:
	pass
try:
	image = urllib.parse.unquote_plus(params["image"])
except:
	pass
try:
	mode = int(params["mode"])
except:
	pass

log("Mode: " + str(mode),xbmc.LOGDEBUG)
log("URL: " + str(url),xbmc.LOGDEBUG)
log("Name: " + str(name),xbmc.LOGDEBUG)

if mode == None or url == None or len(url) < 1:
	log(("Get All"),xbmc.LOGDEBUG)
	get_ln(baseUrl)
elif mode == 1:
	log(("Live Channels"),xbmc.LOGDEBUG)
	genres(url)
elif mode == 3:
	log(("Get Channels"),xbmc.LOGDEBUG)
	channels(url,name)
elif mode == 6:
	log(("Get Stream"),xbmc.LOGDEBUG)
	get_stream(name,url)
elif mode == 9:
	log(("Get Show Categories"),xbmc.LOGDEBUG)
	rails(url)
elif mode == 12:
	log(("Get Shows"),xbmc.LOGDEBUG)
	shows(name,url)
elif mode == 15:
	log(("Get Episodes"),xbmc.LOGDEBUG)
	episodes(name,url)
elif mode == 18:
	log(("Get Movie Categories"),xbmc.LOGDEBUG)
	mcats(name,url)
elif mode == 21:
	log(("Get Movies"),xbmc.LOGDEBUG)
	movies(name,url)
elif mode == 25:
	log(("Get Saved Items"),xbmc.LOGDEBUG)
	saved_items(url,name)
elif mode == 72:
	log(("Save Item"),xbmc.LOGDEBUG)
	save_item(url,name,data,image)
elif mode == 75:
	log(("Save Movie"),xbmc.LOGDEBUG)
	save_movie(url,name,data,image,info_url)
elif mode == 78:
	log(("Save Channel"),xbmc.LOGDEBUG)
	save_channel(url,name,data,image,info)
elif mode == 82:
	log(("Get Show Info"),xbmc.LOGDEBUG)
	desc(url)
elif mode == 85:
	log(("Get Movie Info"),xbmc.LOGDEBUG)
	info(url)
elif mode == 88:
	log(("Delete Item"),xbmc.LOGDEBUG)
	delete_item(url,name,data,image)
elif mode == 91:
	log(("Saved Channel Info"),xbmc.LOGDEBUG)
	channel_info(url)
elif mode == 99:
	log("Play Stream", xbmc.LOGDEBUG)
	PLAY(name,url)

xbmcplugin.endOfDirectory(addon_handle)

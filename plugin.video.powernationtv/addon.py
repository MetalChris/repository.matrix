#!/usr/bin/python
#
#
# Written by MetalChris
# Released under GPL(v2 or Later)

#2026.12.01

import xbmcaddon, urllib.request, urllib.parse, urllib.error, xbmcgui, xbmcplugin, urllib.request, urllib.error, urllib.parse, re, sys, os, xbmcvfs
from bs4 import BeautifulSoup
import html5lib
import http.cookiejar
import ssl
import requests
import urllib3
from urllib3 import poolmanager

#LOGDEBUG

settings = xbmcaddon.Addon(id="plugin.video.powernationtv")
_addon = xbmcaddon.Addon()
_addon_path = _addon.getAddonInfo('path')
addon_path_profile = xbmcvfs.translatePath(_addon.getAddonInfo('profile'))
selfAddon = xbmcaddon.Addon(id='plugin.video.powernationtv')
translation = selfAddon.getLocalizedString
__resource__   = xbmcvfs.translatePath( os.path.join( _addon_path, 'resources', 'lib' ))

sys.path.append(__resource__)

from uas import *
from logger import *

CookieJar = http.cookiejar.LWPCookieJar(os.path.join(addon_path_profile, 'cookies.lwp'))


defaultimage = 'special://home/addons/plugin.video.powernationtv/resources/media/icon.png'
defaultfanart = 'special://home/addons/plugin.video.powernationtv/resources/media/fanart.jpg'
defaultvideo = 'special://home/addons/plugin.video.powernationtv/resources/media/icon.png'
defaulticon = 'special://home/addons/plugin.video.powernationtv/resources/media/icon.png'
baseurl = 'https://www.powernationtv.com/'
login_url = 'https://www.powernationtv.com/user/login?redir=/'

try:
	debug_enabled = ADDON.getSettingBool("log_notice")
except Exception:
	debug_enabled = False

status = "ENABLED" if debug_enabled else "DISABLED"

addon_handle = int(sys.argv[1])
confluence_views = [500,501,503,504,515]
force_views = settings.getSettingBool("force_views")

plugin = 'PowerNation TV'

headers = {'Host': 'www.powernationtv.com', 'User-Agent': ua, 'Referer': 'https://www.powernationtv.com/'
}

def CATEGORIES():
	log(f"[{ADDON_NAME} v{ADDON_VERSION}] [ADD-ON STARTED] [DEBUG: {status}]", level=xbmc.LOGINFO)
	log('SSL: ' + str(ssl.OPENSSL_VERSION),xbmc.LOGDEBUG)
	log('UA: ' + str(ua),xbmc.LOGDEBUG)
	html = get_page(baseurl)
	log('HTML: ' + str(len(html)),xbmc.LOGDEBUG)
	soup = BeautifulSoup(html,'html5lib').find_all('div',{'class':'show_card'})
	log('SOUP: ' + str(len(soup)),xbmc.LOGDEBUG)
	for show in soup:
		url = show.find('a')['href']
		if len(str(url)) < 1:
			continue
		if 'powernation-' in url or 'how-to-videos' in url:
			log('SKIPPED: ' + str(url),xbmc.LOGDEBUG)
			continue
		if not 'shows' in url or 'espanol' in url:
			log('SKIPPED: ' + str(url),xbmc.LOGDEBUG)
			continue
		log('URL:: ' + str(url),xbmc.LOGDEBUG)
		title = show.find('img')['alt'].strip()
		image = show.find('img')['src']
		if ('Shorts' in title) or ('Daily' in title):
			continue
		surl = 'plugin://plugin.video.powernationtv?mode=10&url=' + urllib.parse.quote_plus(url)
		li = xbmcgui.ListItem(title)
		info_tag = li.getVideoInfoTag()
		info_tag.setMediaType("video")
		info_tag.setTitle(title)
		li.setArt({'thumb':image,'fanart':defaultfanart})
		xbmcplugin.addDirectoryItem(handle=addon_handle, url=surl, listitem=li, isFolder=True)
	if force_views:
		xbmc.executebuiltin("Container.SetViewMode(500)")
	xbmcplugin.endOfDirectory(int(sys.argv[1]))


#10
def INDEX(url):
	log('GET SHOWS',xbmc.LOGDEBUG); murl = url
	log('MURL: ' + str(murl),xbmc.LOGDEBUG)
	if 'powernation-' in murl:
		log('POWERNATION SHOW',xbmc.LOGDEBUG)
		PN_SHOW(url)
		sys.exit()
	if 'top-dead-center' in murl:
		TDC(url)
		sys.exit()
	html = get_page(url)
	seasons = BeautifulSoup(html,'html5lib').find_all('li',{'class':'sublink'})
	log('SEASONS: ' + str(len(seasons)),xbmc.LOGDEBUG)
	for s in reversed(seasons):#[x:]:
		season = url + s.find('a')['href']
		log('SEASON: ' + str(season),xbmc.LOGDEBUG)
		log('SEASON: ' + str(urllib.parse.quote_plus(season)),xbmc.LOGDEBUG)
		title = s.find('a').text
		surl = 'plugin://plugin.video.powernationtv?mode=15&url=' + urllib.parse.quote_plus(season) + '&name=' + urllib.parse.quote_plus(title)
		li = xbmcgui.ListItem(title)
		info_tag = li.getVideoInfoTag()
		info_tag.setMediaType("video")
		info_tag.setTitle(title)
		li.setArt({'thumb':defaultimage,'fanart':defaultfanart})
		xbmcplugin.addDirectoryItem(handle=addon_handle, url=surl, listitem=li, isFolder=True)
		xbmcplugin.setContent(addon_handle, 'episodes')#;titles=[]
	soup = BeautifulSoup(html,'html5lib').find_all('div',{'class':'episode'});titles=[]
	for episode in soup:
		#If it's a "coming soon" show, skip it
		if episode.find(class_="coming_soon"):
			continue
		if episode.find(class_='pnplus-episode-logo'):
			continue
		title = episode.find('div', {'class': 'title'}).text.encode('ascii','ignore').strip()
		if title in titles:
			continue
		titles.append(title)
		url = episode.find('a')['href']
		if not 'https:' in url:
			url = 'https:' + episode.find('a')['href']
		image = re.compile('src="(.+?)"').findall(str(episode))[0].replace('&amp;','&')
		if episode.find('i') and len(seasons) > 0:
			continue
		elif len(seasons) == 0:
			if episode.find('span', {'class':'season-text'}):
				season = episode.find('span', {'class':'season-text'})
			else:
				continue
			if episode.find('span', {'class':'episode-text'}):
				episode = episode.find('span', {'class':'episode-text'})
			else:
				continue
			if episode.find('div', {'class':'description'}):
				p = episode.find('div', {'class':'description'})
				plot = p.get_text()
			else:
				plot = title
			s = season.get_text()
			e = episode.get_text()
			season = (int(re.search(r'\d+', s).group()))
			episode = (int(re.search(r'\d+', e).group()))
			log('EPISODE: ' + str(s) + 'x' + str(e),xbmc.LOGDEBUG)
			surl = 'plugin://plugin.video.powernationtv?mode=20&url=' + urllib.parse.quote_plus(url)
			li = xbmcgui.ListItem(title)
			info_tag = li.getVideoInfoTag()
			info_tag.setMediaType("video")
			info_tag.setTitle(title)
			info_tag.setPlot(plot)
			info_tag.setGenres(["Sports"])
			info_tag.setSeason(season)
			info_tag.setEpisode(episode)
			li.setArt({'thumb':image,'fanart':defaultfanart})
			li.setProperty('IsPlayable', 'true')
			xbmcplugin.addDirectoryItem(handle=addon_handle, url=surl, listitem=li, isFolder=False)
			xbmcplugin.setContent(addon_handle, 'episodes')
			xbmcplugin.addSortMethod(addon_handle, xbmcplugin.SORT_METHOD_EPISODE)
	if force_views:
		xbmc.executebuiltin("Container.SetViewMode("+str(confluence_views[settings.getSettingInt("views")])+")")
	xbmcplugin.endOfDirectory(addon_handle)


def TDC(url):
	log('TDC',xbmc.LOGDEBUG)
	html = get_page(url); murl = url
	log('MURL: ' + str(murl),xbmc.LOGDEBUG)
	soup = BeautifulSoup(html,'html5lib').find_all('div',{'class':'episode'})#[1]
	for episode in soup:
		if episode.find('div', {'class':'title'}):
			t = episode.find('div', {'class':'title'})
			title = t.get_text()
		image = episode.find('img')['src']
		url = episode.find('a')['href']
		if episode.find('span', {'class':'season-text'}):
			season = episode.find('span', {'class':'season-text'})
		else:
			continue
		if episode.find('span', {'class':'episode-text'}):
			episode = episode.find('span', {'class':'episode-text'})
		else:
			continue
		if episode.find('div', {'class':'description'}):
			p = episode.find('div', {'class':'description'})
			plot = p.get_text()
		else:
			plot = title
		s = season.get_text()
		e = episode.get_text()
		season = (int(re.search(r'\d+', s).group()))
		episode = (int(re.search(r'\d+', e).group()))
		log('EPISODE: ' + str(s) + 'x' + str(e),xbmc.LOGDEBUG)
		surl = 'plugin://plugin.video.powernationtv?mode=20&url=' + urllib.parse.quote_plus(url)
		li = xbmcgui.ListItem(title)
		info_tag = li.getVideoInfoTag()
		info_tag.setMediaType("video")
		info_tag.setTitle(title)
		info_tag.setPlot(plot)
		info_tag.setGenres(["Sports"])
		info_tag.setSeason(season)
		info_tag.setEpisode(episode)
		li.setArt({'thumb':image,'fanart':defaultfanart})
		li.setProperty('IsPlayable', 'true')
		xbmcplugin.addDirectoryItem(handle=addon_handle, url=surl, listitem=li, isFolder=False)
		xbmcplugin.setContent(addon_handle, 'episodes')
		xbmcplugin.addSortMethod(addon_handle, xbmcplugin.SORT_METHOD_EPISODE)
	if force_views:
		xbmc.executebuiltin("Container.SetViewMode("+str(confluence_views[settings.getSettingInt("views")])+")")
	xbmcplugin.endOfDirectory(addon_handle)


def PN_SHOW(url):
	log('PN_SHOW',xbmc.LOGDEBUG)
	html = get_page(url); murl = url
	log('MURL: ' + str(murl),xbmc.LOGDEBUG)
	soup = BeautifulSoup(html,'html5lib').find_all('li',{'class':'sublink'})
	for sublink in soup:
		url = murl + sublink.find('a')['href']
		if not '-garage' in murl:
			link = PN_LINK(url)
			mode = 20
		else:
			link = url
			mode = 25 #something else
		image = defaultimage
		year = int(sublink.find('a')['data-year'])
		title = sublink.find('a').text + ' ' + str(year)
		if mode == 20:
			log('PN_SHOW MODE 20',xbmc.LOGDEBUG)
			surl = 'plugin://plugin.video.powernationtv?mode=20&url=' + urllib.parse.quote_plus(link)
			li = xbmcgui.ListItem(title)
			info_tag = li.getVideoInfoTag()
			info_tag.setMediaType("video")
			info_tag.setTitle(title)
			info_tag.setPlot(title)
			info_tag.setGenres(["Sports"])
			info_tag.setSeason(year)
			info_tag.setEpisode(1)
			li.setArt({'thumb':image,'fanart':defaultfanart})
			li.setProperty('IsPlayable', 'true')
			xbmcplugin.addDirectoryItem(handle=addon_handle, url=surl, listitem=li, isFolder=False)
			xbmcplugin.setContent(addon_handle, 'episodes')
		else:
			log('PN_SHOW MODE 25',xbmc.LOGDEBUG)
			surl = 'plugin://plugin.video.powernationtv?mode=25&url=' + urllib.parse.quote_plus(link)
			li = xbmcgui.ListItem(title)
			info_tag = li.getVideoInfoTag()
			info_tag.setMediaType("video")
			info_tag.setTitle(title)
			info_tag.setPlot(title)
			info_tag.setGenres(["Sports"])
			info_tag.setSeason(year)
			info_tag.setEpisode(1)
			li.setArt({'thumb':image,'fanart':defaultfanart})
			xbmcplugin.addDirectoryItem(handle=addon_handle, url=surl, listitem=li, isFolder=True)
		xbmcplugin.setContent(addon_handle, 'episodes')
	if force_views:
		xbmc.executebuiltin("Container.SetViewMode("+str(confluence_views[settings.getSettingInt("views")])+")")
	xbmcplugin.endOfDirectory(addon_handle)


def PN_LINK(url):
	log('PN_LINK',xbmc.LOGDEBUG)
	html = get_page(url); murl = url
	soup = BeautifulSoup(html,'html5lib').find_all('div',{'id':'episodes'})
	for video in soup:
		link = video.find('a')['href']
		return link


#15
def BUILD(name, url):
	log('BUILD ' ,xbmc.LOGDEBUG)
	s_num = name.split(' ')[-1]
	log('S_NUM: ' + str(s_num),xbmc.LOGDEBUG)
	if s_num.isnumeric() == False:
		builds(url,s_num)
		sys.exit()
	html = get_page(url)
	soup = BeautifulSoup(html,'html5lib')
	divTag = soup.find_all("div", {"id": "episodes"})
	for tag in divTag:
		tdTags = tag.find_all("div", {"class": "episode"})
	log('divTag: ' + str(len(divTag)),xbmc.LOGDEBUG)
	log('tdTags: ' + str(len(tdTags)),xbmc.LOGDEBUG)
	episodes = tdTags
	EPISODES(episodes,s_num)


#20
def IFRAME(name,url):
	log('URL: ' + str(url),xbmc.LOGDEBUG)
	urls = url.split('/')
	key = urls[4]
	params = {'id': str(key)}
	params = urllib.parse.urlencode(params)
	log('PARAMS: ' + str(params),xbmc.LOGDEBUG)
	paramsurl = 'https://www.powernationtv.com/episode/meta?' + str(params)
	log('PARAMSURL: ' + str(paramsurl),xbmc.LOGDEBUG)
	session = requests.session()
	session.mount('https://', TLSAdapter())
	ss = session.get(url)
	log('SS: ' + str(ss),xbmc.LOGDEBUG)
	X_CSRF_TOKEN = re.compile('name="csrf-token" content="(.+?)"').findall(ss.text)
	log('X_CSRF_TOKEN: ' + str(X_CSRF_TOKEN),xbmc.LOGDEBUG)
	soup = BeautifulSoup(ss.text,'html5lib').find_all('div',{'class':'embargo'})
	if len(soup) > 0:
		embargo = striphtml(str(soup[0])).replace('\n',' ').strip()
		xbmcgui.Dialog().notification(plugin, embargo, defaultimage, 7500, False)
		sys.exit()
	hdrs = {'User-Agent': ua,
		'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
		'Accept': 'application/json, text/javascript, */*; q=0.01',
		'X-Requested-With': 'XMLHttpRequest',
		'X-CSRF-TOKEN': X_CSRF_TOKEN[0],
		'Host': 'www.powernationtv.com',
		'Referer': url}
	page = session.post(paramsurl, headers=hdrs)#.read()
	log('URL:' + str(page.url),xbmc.LOGDEBUG)
	log('HEADERS:' + str(page.headers),xbmc.LOGDEBUG)
	log('PAGE:' + str(page),xbmc.LOGDEBUG)
	canview = re.compile('canView":(.+?),').findall(str(page.text))[0]
	if canview == 'false':
		log('NOT FREE',xbmc.LOGDEBUG)
		xbmcgui.Dialog().notification(plugin, 'Subsription Required for This Episode', defaultimage, 2500, False)
		sys.exit()
		pass
	stream = re.compile('hls_url":"(.+?)"').findall(page.text)[0].replace('\\','').replace('https','http')
	listitem = xbmcgui.ListItem(name)
	log('STREAM: ' + str(stream),xbmc.LOGDEBUG)
	PLAY(name,stream)
	xbmcplugin.endOfDirectory(int(sys.argv[1]))


#25
def PNG(name,url):
	log('PNG',xbmc.LOGDEBUG)
	html = get_page(url)
	code = url.split('?')[-1]
	year = re.compile('year=(.+?)&').findall(code)[0]
	month = re.compile('month=(.+?)#').findall(code)[0]
	soup = BeautifulSoup(html,'html5lib')
	log('SOUP: ' + str(len(soup)),xbmc.LOGDEBUG)
	divTag = soup.find_all('div',{'id':'episodes' +year + month})
	for tag in divTag:
		tdTags = tag.find_all("div", {"class": "episode"})
	log('divTag: ' + str(len(divTag)),xbmc.LOGDEBUG)
	log('tdTags: ' + str(len(tdTags)),xbmc.LOGDEBUG)
	for episode in tdTags:
		title = episode.find('div',{'class':'title'}).text.encode('ascii','ignore').strip()
		image = episode.find('img')['src']
		url = episode.find('a')['href']
		surl = 'plugin://plugin.video.powernationtv?mode=20&url=' + urllib.parse.quote_plus(url)
		plot = episode.find('div',{'class':'description'}).text.encode('ascii','ignore').strip()
		season_info = episode.text.strip().splitlines()[-1:]
		log('SEASON_INFO: ' + str(season_info),xbmc.LOGDEBUG)
		episode = season_info[0].rpartition(' ')[-1]
		log('EPISODE: ' + str(episode),xbmc.LOGDEBUG)
		li = xbmcgui.ListItem(title)
		info_tag = li.getVideoInfoTag()
		info_tag.setMediaType("video")
		info_tag.setTitle(title)
		info_tag.setPlot(plot)
		info_tag.setGenres(["Sports"])
		info_tag.setSeason(0)
		info_tag.setEpisode(episode)
		li.setProperty('IsPlayable', 'True')
		li.setArt({'thumb':image,'fanart':defaultfanart})
		xbmcplugin.addDirectoryItem(handle=addon_handle, url=surl, listitem=li, isFolder=False)
		xbmcplugin.setContent(addon_handle, 'episodes')
		xbmcplugin.addSortMethod(addon_handle, xbmcplugin.SORT_METHOD_EPISODE)
	if force_views:
		xbmc.executebuiltin("Container.SetViewMode("+str(confluence_views[settings.getSettingInt("views")])+")")
	xbmcplugin.endOfDirectory(addon_handle)


#30
def PROJECT(url):
	log('PROJECT',xbmc.LOGDEBUG)
	html = get_page(url); murl = url
	soup = BeautifulSoup(html,'html5lib').find_all('div',{'class':'episode'})
	for episodes in soup:
		if episodes.find('div',{'class':'show'}):
			continue
		title = episodes.find('div',{'class':'title'}).text.encode('ascii','ignore').strip()
		image = episodes.find('img')['src']
		url = episodes.find('a')['href']
		plot = episodes.find('div', {'class':'description'}).text.encode('ascii','ignore').strip()
		season_info = episodes.text.strip().splitlines()[-1:]
		season = season_info[0].split(',')[0]
		season = re.sub(r"\D", "", season)
		episode = season_info[0].split(',')[1]
		episode = re.sub(r"\D", "", episode)
		if episodes.find('div',{'class':'show'}):
			continue
		surl = 'plugin://plugin.video.powernationtv?mode=20&url=' + urllib.parse.quote_plus(url)
		li = xbmcgui.ListItem(title)
		li.setProperty('IsPlayable', 'true')
		info_tag = li.getVideoInfoTag()
		info_tag.setMediaType("video")
		info_tag.setTitle(title)
		info_tag.setPlot(plot)
		info_tag.setGenres(["Sports"])
		info_tag.setSeason(season)
		info_tag.setEpisode(episode)
		li.setArt({'thumb':image,'fanart':defaultfanart})
		xbmcplugin.addDirectoryItem(handle=addon_handle, url=surl, listitem=li, isFolder=False)
	xbmcplugin.setContent(addon_handle, 'episodes')
	xbmcplugin.addSortMethod(addon_handle, xbmcplugin.SORT_METHOD_EPISODE)
	if force_views:
		xbmc.executebuiltin("Container.SetViewMode("+str(confluence_views[settings.getSettingInt("views")])+")")
	xbmcplugin.endOfDirectory(addon_handle)


def builds(url,s_num):
	log('BUILDS ' ,xbmc.LOGDEBUG)
	html = get_page(url)
	soup = BeautifulSoup(html,'html5lib').find_all('div',{'class':'season'})
	episodes = soup
	EPISODES(episodes,s_num)


def EPISODES(episodes,s_num):
	log('EPISODES ' ,xbmc.LOGDEBUG)
	for episode in episodes:
		if episode.find('div', {'class':'title'}):
			t = episode.find('div', {'class':'title'})
			title = t.get_text()
		image = episode.find('img')['src']
		url = episode.find('a')['href']
		if episode.find('div', {'class':'description'}):
			p = episode.find('div', {'class':'description'})
			plot = p.get_text()
		if episode.find('span', {'class':'season-text'}):
			season = episode.find('span', {'class':'season-text'})
		else:
			continue
		if episode.find('span', {'class':'episode-text'}):
			episode = episode.find('span', {'class':'episode-text'})
		else:
			continue
		s = season.get_text()
		e = episode.get_text()
		season = (int(re.search(r'\d+', s).group()))
		episode = (int(re.search(r'\d+', e).group()))
		log('EPISODE: ' + str(s) + 'x' + str(e),xbmc.LOGDEBUG)
		surl = 'plugin://plugin.video.powernationtv?mode=20&url=' + urllib.parse.quote_plus(url)
		li = xbmcgui.ListItem(title)
		info_tag = li.getVideoInfoTag()
		info_tag.setMediaType("video")
		info_tag.setTitle(title)
		info_tag.setPlot(plot)
		info_tag.setGenres(["Sports"])
		info_tag.setSeason(season)
		info_tag.setEpisode(episode)
		li.setArt({'thumb':image,'fanart':defaultfanart})
		li.setProperty('IsPlayable', 'true')
		xbmcplugin.addDirectoryItem(handle=addon_handle, url=surl, listitem=li, isFolder=False)
	xbmcplugin.setContent(addon_handle, 'episodes')
	xbmcplugin.addSortMethod(addon_handle, xbmcplugin.SORT_METHOD_EPISODE)


#99
def PLAY(name,url):
	addon_handle = int(sys.argv[1])
	listitem = xbmcgui.ListItem(path=url)
	log(('### SETRESOLVEDURL ###'),xbmc.LOGDEBUG)
	listitem.setProperty('IsPlayable', 'true')
	listitem.setProperty('inputstream', 'inputstream.adaptive')
	listitem.setProperty('inputstream.adaptive.manifest_type', 'hls')
	listitem.setProperty('inputstream.adaptive.stream_headers', f"User-Agent={ua}")
	listitem.setContentLookup(False)
	listitem.setProperty('IsPlayable', 'true')
	xbmcplugin.setResolvedUrl(int(sys.argv[1]), True, listitem)
	log('URL: ' + str(url),xbmc.LOGINFO)
	xbmcplugin.endOfDirectory(addon_handle)


def striphtml(data):
	p = re.compile(r'<.*?>')
	return p.sub('', data)


def sanitize(data):
	output = ''
	for i in data:
		for current in i:
			if ((current >= '\x20') and (current <= '\xD7FF')) or ((current >= '\xE000') and (current <= '\xFFFD')) or ((current >= '\x10000') and (current <= '\x10FFFF')):
			   output = output + current
	return output


def get_page(url):
	log('URL: ' + str(url),xbmc.LOGDEBUG)
	s = requests.Session()
	s.mount(url, SslOldHttpAdapter())
	html = s.get(url, headers=headers)
	return(html.text)


class SslOldHttpAdapter(requests.adapters.HTTPAdapter):
	def init_poolmanager(self, connections, maxsize, block=False):
		ctx = ssl.create_default_context()
		ctx.set_ciphers('DEFAULT@SECLEVEL=1')

		self.poolmanager = urllib3.poolmanager.PoolManager(
			ssl_version=ssl.PROTOCOL_TLS,
			ssl_context=ctx)


class TLSAdapter(requests.adapters.HTTPAdapter):

	def init_poolmanager(self, connections, maxsize, block=False):
		"""Create and initialize the urllib3 PoolManager."""
		ctx = ssl.create_default_context()
		ctx.set_ciphers('DEFAULT@SECLEVEL=1')
		self.poolmanager = poolmanager.PoolManager(
				num_pools=connections,
				maxsize=maxsize,
				block=block,
				ssl_version=ssl.PROTOCOL_TLS,
				ssl_context=ctx)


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


def unescape(s):
	p = htmllib.HTMLParser(None)
	p.save_bgn()
	p.feed(s)
	return p.save_end()


params = get_params()
url = None
name = None
mode = None
cookie = None

try:
	url = urllib.parse.unquote_plus(params["url"])
except:
	pass
try:
	name = urllib.parse.unquote_plus(params["name"])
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
	log("PowerNation TV Menu",xbmc.LOGDEBUG)
	CATEGORIES()
elif mode == 10:
	log("PowerNation TV Videos",xbmc.LOGDEBUG)
	INDEX(url)
elif mode == 15:
	log("PowerNation TV Build Videos",xbmc.LOGDEBUG)
	BUILD(name,url)
elif mode == 20:
	log("PowerNation TV Play Video",xbmc.LOGDEBUG)
	IFRAME(name,url)
elif mode == 25:
	log("PowerNation Garage",xbmc.LOGDEBUG)
	PNG(name,url)
elif mode == 30:
	log("PowerNation Project",xbmc.LOGDEBUG)
	PROJECT(url)
elif mode == 99:
	log("Play PowerNation Stream",xbmc.LOGDEBUG)
	PLAY(name,url)

xbmcplugin.endOfDirectory(int(sys.argv[1]))

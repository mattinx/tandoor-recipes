import datetime
import requests
from gettext import gettext as _

from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from allauth.core.exceptions import ImmediateHttpResponse
from django.conf import settings
from django.contrib import messages
from django.core.cache import caches
from django.http import HttpResponseBadRequest

class DiscordSocialCustomAdapter(DefaultSocialAccountAdapter):

    def pre_social_login(self, request, sociallogin):
        # Get Discord servers a user is a member of
        # And reject login if not a member of allowed servers
        allowed = True
        guild_ids = []

        try:
            provider = sociallogin.provider.id
            token = sociallogin.token.token
        except AttributeError:
            token = ''

        if provider == "discord" and settings.SOCIAL_DISCORD_ALLOWED_SERVERS:
            # Now we need to make an API call to Discord to get the guilds for the user
            # Using the provided access token for authorization
            response = requests.get(url='https://discordapp.com/api/users/@me/guilds', headers={'Authorization': f'Bearer {token}'})
            if response:
                guild_data = response.json()
                guild_ids = [x['id'] for x in guild_data]

                allowed = False
                for guild in settings.SOCIAL_DISCORD_ALLOWED_SERVERS:
                    if guild in guild_ids:
                        allowed = True
                        break
            else:
                allowed = False

            if not allowed:
                raise ImmediateHttpResponse(HttpResponseBadRequest("Discord user is not a member of our servers"))

        pass
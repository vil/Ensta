import importlib
import json
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import MagicMock, Mock, patch

from ensta.Guest import Guest
from ensta.lib.Exceptions import (
    APIError,
    AuthenticationError,
    FileTypeError,
    SessionError,
)
from ensta.Web import Web
from ensta.WebSession import WebSession


class APIErrorTest(TestCase):
    def test_default_message_is_actionable(self):
        self.assertIn("API Response. Please", str(APIError()))

    def test_custom_message_is_preserved(self):
        self.assertEqual(str(APIError("specific failure")), "specific failure")


class GuestIdentifierTest(TestCase):
    def test_get_uid_handles_unavailable_profile(self):
        guest = Guest.__new__(Guest)

        with patch.object(guest, "profile", return_value=None):
            self.assertIsNone(guest.get_uid("username"))

    def test_get_username_accepts_an_integer_user_id(self):
        guest = Guest.__new__(Guest)
        response = Mock()
        response.json.return_value = {
            "status": "ok",
            "user": {"username": "Example User"},
        }
        session = Mock()
        session.get.return_value = response

        self.assertEqual(guest.get_username(123, session), "exampleuser")
        self.assertIn("/123/info/", session.get.call_args.args[0])


class CredentialRetryTest(TestCase):
    def test_uses_the_configured_number_of_authorization_attempts(self):
        mobile_module = importlib.import_module("ensta.Mobile")
        mobile = mobile_module.Mobile.__new__(mobile_module.Mobile)
        mobile.session = SimpleNamespace(headers={})
        credentials = SimpleNamespace(
            bearer="bearer",
            user_id="user-id",
            username="username",
            phone_id="phone-id",
            stored_identifier="identifier",
            device_id="device-id",
        )

        with patch.object(
            mobile_module, "Credentials", return_value=credentials
        ) as credentials_factory:
            with patch.object(mobile, "authorize", return_value=False):
                with self.assertRaises(AuthenticationError):
                    mobile.refresh_credentials(
                        cycle=1,
                        identifier="identifier",
                        password="password",
                        save_folder="",
                        logging=False,
                        totp_token=None,
                        session_data=None,
                        skip_auth_check=False,
                    )

        self.assertEqual(
            credentials_factory.call_count, mobile.credentials_refresh_max_cycle
        )


class VideoUploadTest(TestCase):
    def test_uses_the_resolved_path_and_closes_the_video_clip(self):
        web_session_module = importlib.import_module("ensta.WebSession")
        web_session = WebSession.__new__(WebSession)
        video_clip = MagicMock()
        video_clip.__enter__.return_value = video_clip
        video_clip.duration = 2.5
        video_clip.size = (640, 360)

        with tempfile.NamedTemporaryFile(suffix=".mp4") as media_file:
            media_path = Path(media_file.name)
            web_session.media_resolver = Mock()
            web_session.media_resolver.resolve_url.return_value = media_path
            web_session.user_id = "user-id"
            response = Mock()
            response.json.return_value = {"status": "ok"}
            web_session.request_session = Mock()
            web_session.request_session.post.return_value = response

            with patch.object(
                web_session_module, "VideoFileClip", return_value=video_clip
            ) as video_file_clip:
                with patch.object(
                    web_session, "upload_image", return_value="uploaded"
                ):
                    result = web_session._upload_video(
                        "https://example.test/video.mp4", thumbnail="thumbnail.jpg"
                    )

        self.assertEqual(result, "uploaded")
        video_file_clip.assert_called_once_with(str(media_path))
        video_clip.__exit__.assert_called_once()

    def test_upload_media_rejects_files_with_unknown_types(self):
        web_session = WebSession.__new__(WebSession)

        with self.assertRaises(FileTypeError):
            web_session.upload_media("unknown-extension.not-a-media-type")


class WebSessionRetryTest(TestCase):
    def test_invalid_new_session_does_not_start_another_login(self):
        web_module = importlib.import_module("ensta.Web")
        web = Web.__new__(Web)
        web.identifier = "identifier"
        web.password = "password"
        web.proxy = None
        web.totp_token = None
        web.skip_auth_verification = False
        web.save = None
        web.file = None

        with patch.object(
            web_module, "new_session_id", return_value=json.dumps({})
        ) as login:
            with patch.object(
                WebSession, "__init__", side_effect=SessionError("invalid")
            ):
                with self.assertRaises(SessionError):
                    web.new_session()

        login.assert_called_once()

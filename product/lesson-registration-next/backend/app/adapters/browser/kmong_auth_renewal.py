"""Opt-in foreground Kmong native request forwarding; no credential inspection.

The worker must have independently verified explicit egress in addition to PAC.
This class cannot authorize a work or establish login. The normal D8 verdict
remains required after the website's own refresh script runs.
"""
import logging
from urllib.parse import urlsplit

from playwright.sync_api import Error as PlaywrightError

_ENDPOINT = "https://kid.kmong.com/api/authentication/v1/refresh"
_START = "https://kmong.com/my-gigs"
_DOCUMENT_NETLOC = "kmong.com"


class KmongReadRenewal:
    def __init__(self, page, guard_log, reserve):
        self.page = page
        self.log = guard_log
        self.reserve = reserve
        self.started = False
        self.attempted = False

    def handle(self, route) -> bool:
        """True only when this exact request has been consumed; else normal guard applies."""
        request = route.request
        try:
            main_frame = request.frame == self.page.main_frame
            if (request.method == "GET" and request.url == _START
                    and main_frame and request.is_navigation_request()):
                self.started = True
                return False
            if request.method != "POST" or request.url != _ENDPOINT:
                return False
            if not main_frame or request.resource_type not in {"xhr", "fetch"}:
                return False
            parts = urlsplit(request.frame.url)
            if (not self.started or parts.scheme != "https" or parts.netloc != _DOCUMENT_NETLOC
                    or parts.path != "/auth-refreshing" or parts.fragment
                    or request.redirected_from is not None):
                return False
        except (PlaywrightError, ValueError):
            return False

        if self.attempted:
            self.log.auth_renewal_failed = True
            return False
        reserved = self.reserve()
        if reserved != "reserved":
            if reserved == "already_attempted":
                self.log.auth_renewal_failed = True
            return False
        self.attempted = True
        from app.observability.external_http import context_metrics
        metrics = context_metrics(getattr(self.page, "context", None))
        if metrics is not None:
            metrics.request(request, source="direct")
        response = None
        try:
            # Forward only the intercepted original native request once; no
            # headers/body/cookies read or copied, no redirects or retries.
            response = route.fetch(max_redirects=0, max_retries=0, timeout=5000)
            status = response.status
            logging.getLogger("uvicorn.error").info("kmong foreground auth renewal http_status=%d", status)
            if metrics is not None:
                metrics.response(request, status, source="direct")
            # Even a 202 is not admitted if the response identity differs.
            if status == 202 and response.url == _ENDPOINT:
                route.fulfill(response=response)
            else:
                self.log.auth_renewal_failed = True
                route.abort("blockedbyclient")
        except PlaywrightError:
            self.log.auth_renewal_failed = True
            if metrics is not None and response is None:
                metrics.failure(request, "other", source="direct")
            logging.getLogger("uvicorn.error").info("kmong foreground auth renewal transport_error")
            try:
                route.abort("blockedbyclient")
            except PlaywrightError:
                pass
        finally:
            if response is not None:
                try:
                    response.dispose()
                except PlaywrightError:
                    pass
        return True

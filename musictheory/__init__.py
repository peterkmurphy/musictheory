# -*- coding: UTF-8 -*-
# __init__.py: Defines the module for musictheory.
#
# Copyright (c) 2008-2026 Peter Murphy <peterkmurphy@gmail.com>
# All rights reserved.
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions are met:
#     * Redistributions of source code must retain the above copyright
#       notice, this list of conditions and the following disclaimer.
#     * Redistributions in binary form must reproduce the above copyright
#       notice, this list of conditions and the following disclaimer in the
#       documentation and/or other materials provided with the distribution.
#     * The names of its contributors may not be used to endorse or promote
#       products derived from this software without specific prior written
#       permission.
#
# THIS SOFTWARE IS PROVIDED BY THE CONTRIBUTORS ''AS IS'' AND ANY
# EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
# WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
# DISCLAIMED. IN NO EVENT SHALL THE CONTRIBUTORS BE LIABLE FOR ANY
# DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES
# (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES;
# LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND
# ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
# (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
# SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

from typing import TYPE_CHECKING

from . import musutility, scales, temperament

# chords registers global chord definitions on import. Keep it lazy so unit
# tests that expect a sparsely populated WestTemp chord map still work.
if TYPE_CHECKING:
    from . import chords as chords

__all__ = ["chords", "musutility", "scales", "temperament"]
__author__ = "Peter Murphy (peterkmurphy@gmail.com)"
__version__ = "0.7"
__copyright__ = "Copyright (c) 2008-2026 Peter Murphy"
__license__ = "BSD (3 clause)"
__package__ = "musictheory"


def __getattr__(name: str):
    if name == "chords":
        # importlib avoids re-entering this __getattr__ (unlike "from . import chords")
        import importlib

        module = importlib.import_module(".chords", __name__)
        globals()["chords"] = module
        return module
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

# -*- coding: UTF-8 -*-
# musutility.py: Defines utility functions not properly part of other modules.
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

"""Provides sequence helpers used by scales, chords, and HTML table formatting."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from typing import TypeVar

T = TypeVar("T")

# Sequence helpers used by scales, chords, and HTML table formatting.


def seqtostr(value: Sequence[object]) -> str:
    """Returns the items of *value* as a comma-separated string.

    Example::

        seqtostr([1, 2, 3]) == "1, 2, 3"

    An empty sequence yields ``""``. Prefer ``repseq()`` when each item
    needs a ``pre_process`` transform.

    Args:
        value: Items to join.

    Returns:
        Comma-separated string form of *value*.
    """
    return ", ".join(str(i) for i in value)


def rotate[T](seq: Sequence[T], offset: int) -> Sequence[T]:
    """Returns a copy of *seq* rotated left by *offset* places.

    Elements shifted off the front are appended at the end. A negative
    *offset* rotates right by ``abs(offset)`` places. An empty sequence or
    ``offset == 0`` returns *seq* unchanged.

    Adapted from an algorithm by Thorsten Kampe (with support for empty
    sequences and right shifts):
    http://bytes.com/topic/python/answers/36070-rotating-lists

    Args:
        seq: Sequence to rotate.
        offset: Places to rotate left (negative rotates right).

    Returns:
        The rotated sequence (or *seq* itself when there is nothing to do).
    """
    if (len(seq) == 0) or (offset == 0):
        return seq
    else:
        offsetmod = offset % len(seq)
        as_list = list(seq)
        return as_list[offsetmod:] + as_list[:offsetmod]


def scalar_addition(seq: Sequence[int], scalar: int, mod: int = 0) -> list[int]:
    """Returns *seq* with *scalar* added to every element.

    Args:
        seq: Sequence of numbers.
        scalar: Value added to each element (use a negative value to subtract).
        mod: If non-zero, each sum is taken modulo *mod*. If ``0`` (default),
            no modulus is applied.

    Returns:
        New list of summed (and optionally wrapped) values.

    This is the additive counterpart of scalar multiplication on a sequence.
    """
    if mod == 0:
        return [(index + scalar) for index in seq]
    else:
        return [((index + scalar) % mod) for index in seq]


def rotate_and_zero(seq: Sequence[int], offset: int, mod: int = 0) -> Sequence[int]:
    """Rotate *seq*, then shift values so the first element becomes 0.

    Steps:

    1. Rotate left by *offset* (see ``rotate()``).
    2. Subtract the new first element from every entry (via
       ``scalar_addition()``), optionally modulo *mod*.

    The result always starts with ``0`` unless *seq* is empty. Used when
    deriving scale modes and chord inversions / synonyms.

    Args:
        seq: Sequence of numbers.
        offset: Left-rotation distance (see ``rotate()``).
        mod: If non-zero, apply modulus after the zeroing shift. If ``0``
            (default), no modulus is applied.

    Returns:
        Rotated-and-zeroed sequence, or *seq* unchanged when empty.
    """
    if len(seq) == 0:
        return seq
    rotated_seq = rotate(seq, offset)
    first_elem = rotated_seq[0]
    return scalar_addition(rotated_seq, 0 - first_elem, mod)


def multislice[T](
    seq: Sequence[T],
    indices: Sequence[int],
    mod: int = 0,
    offset: int = 0,
) -> list[T]:
    """Picks elements of *seq* by index, after an optional left rotation.

    Args:
        seq: Source sequence.
        indices: Indices into the (rotated) sequence. Each entry selects
            one element; order in *indices* is preserved in the result.
        mod: If non-zero, each index is reduced with ``index % mod`` before
            lookup. If ``0`` (default), indices are used as given.
        offset: Left-rotate *seq* by this many places **before** indexing
            (see ``rotate()``).

    Returns:
        List of selected elements.

    Note:
        Despite the historical name “slice”, this is an index gather, not a
        Python ``slice`` object. Rotation runs first; indexing second.
    """
    if mod == 0:
        return [rotate(seq, offset)[index] for index in indices]
    else:
        return [rotate(seq, offset)[index % mod] for index in indices]


def repseq(
    seq: Sequence[object],
    pre_process: Callable[[object], object] = lambda x: x,
) -> str:
    """Returns the items of *seq* as a comma-separated string.

    Example::

        repseq([1, 2, 3]) == "1, 2, 3"
        repseq([1, 2], lambda x: x * 2) == "2, 4"

    Args:
        seq: Sequence of items.
        pre_process: Called on each item before ``str(...)``. Default is
            the identity function.

    Returns:
        Comma-separated string form of the (possibly transformed) items.

    See also ``seqtostr()`` for the simpler no-transform case.
    """
    SPACECOMMA = ", "
    if len(seq) == 0:
        return ""
    str_out = "".join(
        [(str(pre_process(item)) + SPACECOMMA) for item in seq[:-1]]
    ) + str(pre_process(seq[-1]))
    return str_out


def enl_seq[T](
    seq_of_seq: Sequence[Sequence[T]],
    otherentries: Sequence[T],
) -> list[list[T]]:
    """Extends each sequence in *seq_of_seq* with each value in *otherentries*.

    For every ``row`` in *seq_of_seq* and every ``item`` in *otherentries*,
    append ``list(row) + [item]`` to the result (Cartesian expansion by one
    element). Used when building chord tone patterns.

    Example::

        enl_seq([[0, 4]], [7, 8]) == [[0, 4, 7], [0, 4, 8]]

    Args:
        seq_of_seq: Rows to extend (each row is a sequence of items).
        otherentries: Values to append, one per output row variant.

    Returns:
        All ``list(row) + [item]`` combinations.
    """
    ret: list[list[T]] = []
    for i in seq_of_seq:
        for j in otherentries:
            ret.append(list(i) + [j])
    return ret


def norm_seq(seq: Sequence[int], mod: int) -> list[int]:
    """Returns the sorted unique residues of *seq* modulo *mod*.

    Each value is reduced with ``x % mod``, duplicates are removed, and the
    result is sorted ascending. Useful for looking up chords by pitch-class
    pattern.

    Args:
        seq: Sequence of numbers.
        mod: Modulus applied to each value (must be non-zero in practice).

    Returns:
        Sorted list of unique residues modulo *mod*.
    """
    sorted_seq = sorted([x % mod for x in seq])

    # Remove duplicates (Python FAQ idiom).
    last = sorted_seq[-1]
    for i in range(len(sorted_seq) - 2, -1, -1):
        if last == sorted_seq[i]:
            del sorted_seq[i]
        else:
            last = sorted_seq[i]
    return sorted_seq

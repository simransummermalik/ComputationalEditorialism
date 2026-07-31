"""Oriented transformation squares and discrete judgment circulation.

An edge logit is oriented from ``tail`` to ``head``.  A scalar judgment
potential therefore induces the edge flow ``potential[head] -
potential[tail]``.  Summing that flow around a closed square is exactly zero,
including when the scalar potential contains interactions between layout
variables.  Non-zero face circulation measures closed-loop inconsistency; it
is not, by itself, evidence of a particular psychological mechanism.

The least-squares routine below projects an arbitrary edge flow onto scalar
potential differences and reports the unexplained residual.  It intentionally
makes no harmonic-component claim: that would require additional topological
and inner-product assumptions that this benchmark does not impose.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
import math

from .interventions import DEFAULT_MAGNITUDE, symmetric_values
from .schemas import LAYOUT_PARAMETERS, LayoutSpec


_GEOMETRY_TOLERANCE = 1e-12


def _require_text(owner: str, name: str, value: object) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{owner}.{name} must be a non-empty string")


def _require_layout_variable(owner: str, value: object) -> str:
    if not isinstance(value, str) or value not in LAYOUT_PARAMETERS:
        raise ValueError(f"{owner} must be one of {LAYOUT_PARAMETERS}")
    return value


def _finite_number(owner: str, value: object) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{owner} must be a number")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError(f"{owner} must be finite")
    return result


@dataclass(frozen=True, slots=True)
class StyleVertex:
    """One layout at a corner of a transformation square."""

    vertex_id: str
    layout: LayoutSpec

    def __post_init__(self) -> None:
        _require_text("StyleVertex", "vertex_id", self.vertex_id)
        if not isinstance(self.layout, LayoutSpec):
            raise TypeError("StyleVertex.layout must be a LayoutSpec")
        if self.vertex_id != self.layout.layout_id:
            raise ValueError("StyleVertex.vertex_id must equal layout.layout_id")


@dataclass(frozen=True, slots=True)
class OrientedEdge:
    """A positive-coordinate layout transformation from tail to head."""

    edge_id: str
    tail_id: str
    head_id: str
    variable: str

    def __post_init__(self) -> None:
        for name in ("edge_id", "tail_id", "head_id"):
            _require_text("OrientedEdge", name, getattr(self, name))
        if self.tail_id == self.head_id:
            raise ValueError("OrientedEdge endpoints must be distinct")
        _require_layout_variable("OrientedEdge.variable", self.variable)


@dataclass(frozen=True, slots=True)
class StyleFace:
    """An oriented square with a signed cellular boundary.

    ``vertex_cycle`` follows the face orientation.  ``boundary`` contains
    ``(edge_id, sign)`` pairs in the same traversal order; a negative sign
    means traversing that positively oriented edge backwards.
    """

    face_id: str
    anchor_id: str
    variables: tuple[str, str]
    vertex_cycle: tuple[str, str, str, str]
    boundary: tuple[tuple[str, int], tuple[str, int], tuple[str, int], tuple[str, int]]

    def __post_init__(self) -> None:
        _require_text("StyleFace", "face_id", self.face_id)
        _require_text("StyleFace", "anchor_id", self.anchor_id)

        try:
            variables = tuple(self.variables)
        except TypeError as exc:
            raise TypeError("StyleFace.variables must be a two-item sequence") from exc
        if len(variables) != 2:
            raise ValueError("StyleFace.variables must contain exactly two variables")
        for variable in variables:
            _require_layout_variable("StyleFace.variables", variable)
        if variables[0] == variables[1]:
            raise ValueError("StyleFace.variables must be distinct")
        object.__setattr__(self, "variables", variables)

        try:
            vertex_cycle = tuple(self.vertex_cycle)
        except TypeError as exc:
            raise TypeError("StyleFace.vertex_cycle must be a four-item sequence") from exc
        if len(vertex_cycle) != 4:
            raise ValueError("StyleFace.vertex_cycle must contain exactly four vertices")
        for vertex_id in vertex_cycle:
            _require_text("StyleFace", "vertex_cycle item", vertex_id)
        if len(set(vertex_cycle)) != 4:
            raise ValueError("StyleFace.vertex_cycle vertices must be unique")
        object.__setattr__(self, "vertex_cycle", vertex_cycle)

        try:
            raw_boundary = tuple(self.boundary)
        except TypeError as exc:
            raise TypeError("StyleFace.boundary must be a four-item sequence") from exc
        if len(raw_boundary) != 4:
            raise ValueError("StyleFace.boundary must contain exactly four edges")
        boundary: list[tuple[str, int]] = []
        for item in raw_boundary:
            if not isinstance(item, Sequence) or isinstance(item, (str, bytes)):
                raise TypeError("each StyleFace.boundary item must be (edge_id, sign)")
            if len(item) != 2:
                raise ValueError("each StyleFace.boundary item must have length two")
            edge_id, sign = item
            _require_text("StyleFace", "boundary edge_id", edge_id)
            if isinstance(sign, bool) or not isinstance(sign, int) or sign not in (-1, 1):
                raise ValueError("StyleFace boundary signs must be +1 or -1")
            boundary.append((edge_id, sign))
        if len({edge_id for edge_id, _ in boundary}) != 4:
            raise ValueError("StyleFace.boundary edges must be unique")
        object.__setattr__(self, "boundary", tuple(boundary))


@dataclass(frozen=True, slots=True)
class StyleComplex:
    """A validated collection of vertices, edges, and oriented square faces."""

    vertices: tuple[StyleVertex, ...]
    edges: tuple[OrientedEdge, ...]
    faces: tuple[StyleFace, ...]

    def __post_init__(self) -> None:
        try:
            vertices = tuple(self.vertices)
            edges = tuple(self.edges)
            faces = tuple(self.faces)
        except TypeError as exc:
            raise TypeError("StyleComplex cells must be iterable") from exc
        object.__setattr__(self, "vertices", vertices)
        object.__setattr__(self, "edges", edges)
        object.__setattr__(self, "faces", faces)

        if not vertices:
            raise ValueError("StyleComplex must contain at least one vertex")
        if not all(isinstance(vertex, StyleVertex) for vertex in vertices):
            raise TypeError("StyleComplex.vertices must contain StyleVertex values")
        if not all(isinstance(edge, OrientedEdge) for edge in edges):
            raise TypeError("StyleComplex.edges must contain OrientedEdge values")
        if not all(isinstance(face, StyleFace) for face in faces):
            raise TypeError("StyleComplex.faces must contain StyleFace values")

        vertex_by_id = _unique_cells("vertex", vertices, "vertex_id")
        edge_by_id = _unique_cells("edge", edges, "edge_id")
        _unique_cells("face", faces, "face_id")

        for edge in edges:
            if edge.tail_id not in vertex_by_id or edge.head_id not in vertex_by_id:
                raise ValueError(f"edge {edge.edge_id!r} references an unknown vertex")
            tail = vertex_by_id[edge.tail_id].layout
            head = vertex_by_id[edge.head_id].layout
            if (tail.content_id, tail.template, tail.domain) != (
                head.content_id,
                head.template,
                head.domain,
            ):
                raise ValueError(
                    f"edge {edge.edge_id!r} changes content or presentation identity"
                )
            changed = tuple(
                variable
                for variable in LAYOUT_PARAMETERS
                if not math.isclose(
                    tail.parameter(variable),
                    head.parameter(variable),
                    rel_tol=0.0,
                    abs_tol=_GEOMETRY_TOLERANCE,
                )
            )
            if changed != (edge.variable,):
                raise ValueError(
                    f"edge {edge.edge_id!r} must change exactly {edge.variable!r}; "
                    f"changed {changed}"
                )
            if head.parameter(edge.variable) <= tail.parameter(edge.variable):
                raise ValueError(
                    f"edge {edge.edge_id!r} must point in the positive "
                    f"{edge.variable} direction"
                )

        for face in faces:
            self._validate_face(face, vertex_by_id, edge_by_id)

    @staticmethod
    def _validate_face(
        face: StyleFace,
        vertex_by_id: Mapping[str, StyleVertex],
        edge_by_id: Mapping[str, OrientedEdge],
    ) -> None:
        missing_vertices = set(face.vertex_cycle).difference(vertex_by_id)
        if missing_vertices:
            raise ValueError(
                f"face {face.face_id!r} references unknown vertices: "
                f"{sorted(missing_vertices)}"
            )
        missing_edges = {edge_id for edge_id, _ in face.boundary}.difference(edge_by_id)
        if missing_edges:
            raise ValueError(
                f"face {face.face_id!r} references unknown edges: "
                f"{sorted(missing_edges)}"
            )

        boundary_edges = tuple(edge_by_id[edge_id] for edge_id, _ in face.boundary)
        boundary_variables = tuple(edge.variable for edge in boundary_edges)
        if set(boundary_variables) != set(face.variables) or any(
            boundary_variables[index]
            == boundary_variables[(index + 1) % len(boundary_variables)]
            for index in range(len(boundary_variables))
        ):
            raise ValueError(
                f"face {face.face_id!r} boundary must alternate its two variables"
            )

        incidence = {vertex_id: 0 for vertex_id in face.vertex_cycle}
        for index, (edge, (_, sign)) in enumerate(zip(boundary_edges, face.boundary)):
            traversed = (
                (edge.tail_id, edge.head_id)
                if sign == 1
                else (edge.head_id, edge.tail_id)
            )
            expected = (
                face.vertex_cycle[index],
                face.vertex_cycle[(index + 1) % len(face.vertex_cycle)],
            )
            if traversed != expected:
                raise ValueError(
                    f"face {face.face_id!r} boundary is not its declared vertex cycle"
                )
            if edge.tail_id not in incidence or edge.head_id not in incidence:
                raise ValueError(
                    f"face {face.face_id!r} boundary leaves its vertex cycle"
                )
            incidence[edge.tail_id] -= sign
            incidence[edge.head_id] += sign
        if any(coefficient != 0 for coefficient in incidence.values()):
            raise ValueError(f"face {face.face_id!r} has a non-closed boundary")

    @property
    def vertex_by_id(self) -> dict[str, StyleVertex]:
        return {vertex.vertex_id: vertex for vertex in self.vertices}

    @property
    def edge_by_id(self) -> dict[str, OrientedEdge]:
        return {edge.edge_id: edge for edge in self.edges}

    @property
    def face_by_id(self) -> dict[str, StyleFace]:
        return {face.face_id: face for face in self.faces}


def _unique_cells(
    label: str, cells: Sequence[object], identifier_name: str
) -> dict[str, object]:
    result: dict[str, object] = {}
    for cell in cells:
        identifier = getattr(cell, identifier_name)
        if identifier in result:
            raise ValueError(f"duplicate {label} id: {identifier!r}")
        result[identifier] = cell
    return result


def build_transformation_squares(
    anchor: LayoutSpec,
    variable_pairs: Iterable[Sequence[str]],
    magnitude: float = DEFAULT_MAGNITUDE,
) -> StyleComplex:
    """Build disjoint, consistently oriented intervention squares.

    For variables ``(u, v)``, the vertex cycle is ``(00, 10, 11, 01)``.
    Every stored edge points toward the higher value of its variable, while
    the face boundary is ``(+u_bottom, +v_right, -u_top, -v_left)``.
    """

    if not isinstance(anchor, LayoutSpec):
        raise TypeError("anchor must be a LayoutSpec")
    magnitude_value = _finite_number("magnitude", magnitude)
    if not 0.0 < magnitude_value <= 0.5:
        raise ValueError("magnitude must be in (0, 0.5]")

    try:
        raw_pairs = tuple(variable_pairs)
    except TypeError as exc:
        raise TypeError("variable_pairs must be iterable") from exc
    if not raw_pairs:
        raise ValueError("variable_pairs cannot be empty")

    pairs: list[tuple[str, str]] = []
    unordered_seen: set[frozenset[str]] = set()
    for index, raw_pair in enumerate(raw_pairs):
        if isinstance(raw_pair, (str, bytes)):
            raise TypeError(f"variable_pairs[{index}] must be a two-item sequence")
        try:
            pair = tuple(raw_pair)
        except TypeError as exc:
            raise TypeError(
                f"variable_pairs[{index}] must be a two-item sequence"
            ) from exc
        if len(pair) != 2:
            raise ValueError(f"variable_pairs[{index}] must contain two variables")
        u = _require_layout_variable(f"variable_pairs[{index}][0]", pair[0])
        v = _require_layout_variable(f"variable_pairs[{index}][1]", pair[1])
        if u == v:
            raise ValueError(f"variable_pairs[{index}] variables must be distinct")
        unordered = frozenset((u, v))
        if unordered in unordered_seen:
            raise ValueError(f"duplicate transformation square for {u!r} and {v!r}")
        unordered_seen.add(unordered)
        pairs.append((u, v))

    vertices: list[StyleVertex] = []
    edges: list[OrientedEdge] = []
    faces: list[StyleFace] = []
    for u, v in pairs:
        try:
            u_low, u_high = symmetric_values(anchor.parameter(u), magnitude_value)
            v_low, v_high = symmetric_values(anchor.parameter(v), magnitude_value)
        except ValueError as exc:
            raise ValueError(
                f"cannot build the {u!r} x {v!r} square around "
                f"anchor {anchor.layout_id!r}: {exc}"
            ) from exc

        face_token = f"{anchor.layout_id}:{u}x{v}"
        corner_values = (
            ("00", u_low, v_low),
            ("10", u_high, v_low),
            ("11", u_high, v_high),
            ("01", u_low, v_high),
        )
        corner_ids: dict[str, str] = {}
        for corner, u_value, v_value in corner_values:
            vertex_id = f"vertex:{face_token}:{corner}"
            layout = anchor.with_parameter(u, u_value, variant_id=vertex_id)
            layout = layout.with_parameter(v, v_value, variant_id=vertex_id)
            vertices.append(StyleVertex(vertex_id=vertex_id, layout=layout))
            corner_ids[corner] = vertex_id

        edge_specs = (
            ("u-bottom", corner_ids["00"], corner_ids["10"], u),
            ("v-right", corner_ids["10"], corner_ids["11"], v),
            ("u-top", corner_ids["01"], corner_ids["11"], u),
            ("v-left", corner_ids["00"], corner_ids["01"], v),
        )
        face_edges: list[str] = []
        for label, tail_id, head_id, variable in edge_specs:
            edge_id = f"edge:{face_token}:{label}"
            edges.append(
                OrientedEdge(
                    edge_id=edge_id,
                    tail_id=tail_id,
                    head_id=head_id,
                    variable=variable,
                )
            )
            face_edges.append(edge_id)

        faces.append(
            StyleFace(
                face_id=f"face:{face_token}",
                anchor_id=anchor.layout_id,
                variables=(u, v),
                vertex_cycle=(
                    corner_ids["00"],
                    corner_ids["10"],
                    corner_ids["11"],
                    corner_ids["01"],
                ),
                boundary=(
                    (face_edges[0], 1),
                    (face_edges[1], 1),
                    (face_edges[2], -1),
                    (face_edges[3], -1),
                ),
            )
        )

    return StyleComplex(vertices=tuple(vertices), edges=tuple(edges), faces=tuple(faces))


def _complete_numeric_mapping(
    owner: str, values: Mapping[str, float], expected_ids: Iterable[str]
) -> dict[str, float]:
    if not isinstance(values, Mapping):
        raise TypeError(f"{owner} must be a mapping")
    expected = set(expected_ids)
    supplied = set(values)
    missing = expected.difference(supplied)
    unexpected = supplied.difference(expected)
    if missing or unexpected:
        details: list[str] = []
        if missing:
            details.append(f"missing {sorted(missing)}")
        if unexpected:
            details.append(f"unexpected {sorted(unexpected)}")
        raise ValueError(f"{owner} keys do not match the complex: {'; '.join(details)}")
    return {identifier: _finite_number(f"{owner}[{identifier!r}]", values[identifier]) for identifier in expected}


def edge_logits_from_potential(
    complex_: StyleComplex, vertex_potentials: Mapping[str, float]
) -> dict[str, float]:
    """Return the exact gradient edge flow induced by vertex potentials."""

    if not isinstance(complex_, StyleComplex):
        raise TypeError("complex_ must be a StyleComplex")
    potentials = _complete_numeric_mapping(
        "vertex_potentials",
        vertex_potentials,
        (vertex.vertex_id for vertex in complex_.vertices),
    )
    return {
        edge.edge_id: potentials[edge.head_id] - potentials[edge.tail_id]
        for edge in complex_.edges
    }


def face_circulations(
    complex_: StyleComplex, edge_logits: Mapping[str, float]
) -> dict[str, float]:
    """Compute each face's signed closed-loop edge-logit sum."""

    if not isinstance(complex_, StyleComplex):
        raise TypeError("complex_ must be a StyleComplex")
    logits = _complete_numeric_mapping(
        "edge_logits", edge_logits, (edge.edge_id for edge in complex_.edges)
    )
    return {
        face.face_id: math.fsum(sign * logits[edge_id] for edge_id, sign in face.boundary)
        for face in complex_.faces
    }


@dataclass(frozen=True, slots=True)
class PotentialFit:
    """Weighted projection of edge logits onto scalar-potential differences."""

    potentials: dict[str, float]
    predicted_edge_logits: dict[str, float]
    residuals: dict[str, float]
    gauge_vertices: tuple[str, ...]
    total_energy: float
    gradient_energy: float
    residual_energy: float
    gradient_fraction: float
    residual_fraction: float
    orthogonality_error: float
    energy_balance_error: float
    exact: bool

    @property
    def is_exact(self) -> bool:
        """Alias that reads naturally in conditional code."""

        return self.exact


def least_squares_potential(
    complex_: StyleComplex,
    edge_logits: Mapping[str, float],
    edge_weights: Mapping[str, float] | None = None,
    *,
    tolerance: float = 1e-10,
) -> PotentialFit:
    """Recover the weighted least-squares scalar potential without dependencies.

    One lexicographically selected vertex per connected component is fixed to
    zero.  This only chooses the additive gauge and does not change predicted
    edge differences.
    """

    if not isinstance(complex_, StyleComplex):
        raise TypeError("complex_ must be a StyleComplex")
    tolerance_value = _finite_number("tolerance", tolerance)
    if tolerance_value < 0.0:
        raise ValueError("tolerance must be non-negative")
    edge_ids = tuple(edge.edge_id for edge in complex_.edges)
    logits = _complete_numeric_mapping("edge_logits", edge_logits, edge_ids)
    if edge_weights is None:
        weights = {edge_id: 1.0 for edge_id in edge_ids}
    else:
        weights = _complete_numeric_mapping("edge_weights", edge_weights, edge_ids)
        nonpositive = [edge_id for edge_id, weight in weights.items() if weight <= 0.0]
        if nonpositive:
            raise ValueError(
                f"edge_weights must be positive; invalid {sorted(nonpositive)}"
            )

    vertex_ids = tuple(vertex.vertex_id for vertex in complex_.vertices)
    components = _connected_components(vertex_ids, complex_.edges)
    potentials = {vertex_id: 0.0 for vertex_id in vertex_ids}
    gauge_vertices: list[str] = []
    edges_by_component: dict[str, list[OrientedEdge]] = {
        component[0]: [] for component in components
    }
    component_for_vertex = {
        vertex_id: component[0]
        for component in components
        for vertex_id in component
    }
    for edge in complex_.edges:
        edges_by_component[component_for_vertex[edge.tail_id]].append(edge)

    for component in components:
        gauge = component[0]
        gauge_vertices.append(gauge)
        if len(component) == 1:
            continue
        index = {vertex_id: position for position, vertex_id in enumerate(component)}
        size = len(component)
        laplacian = [[0.0 for _ in range(size)] for _ in range(size)]
        rhs = [0.0 for _ in range(size)]
        for edge in edges_by_component[gauge]:
            tail = index[edge.tail_id]
            head = index[edge.head_id]
            weight = weights[edge.edge_id]
            observed = logits[edge.edge_id]
            laplacian[tail][tail] += weight
            laplacian[head][head] += weight
            laplacian[tail][head] -= weight
            laplacian[head][tail] -= weight
            rhs[tail] -= weight * observed
            rhs[head] += weight * observed

        # component is sorted and its first vertex is the fixed zero gauge.
        reduced = [row[1:] for row in laplacian[1:]]
        solution = _solve_linear_system(reduced, rhs[1:])
        for vertex_id, value in zip(component[1:], solution):
            potentials[vertex_id] = value

    predicted = {
        edge.edge_id: potentials[edge.head_id] - potentials[edge.tail_id]
        for edge in complex_.edges
    }
    residuals = {
        edge_id: logits[edge_id] - predicted[edge_id] for edge_id in edge_ids
    }
    total_energy = math.fsum(weights[edge_id] * logits[edge_id] ** 2 for edge_id in edge_ids)
    gradient_energy = math.fsum(
        weights[edge_id] * predicted[edge_id] ** 2 for edge_id in edge_ids
    )
    residual_energy = math.fsum(
        weights[edge_id] * residuals[edge_id] ** 2 for edge_id in edge_ids
    )
    orthogonality_error = math.fsum(
        weights[edge_id] * predicted[edge_id] * residuals[edge_id]
        for edge_id in edge_ids
    )
    energy_balance_error = total_energy - gradient_energy - residual_energy
    if total_energy == 0.0:
        gradient_fraction = 1.0
        residual_fraction = 0.0
    else:
        gradient_fraction = gradient_energy / total_energy
        residual_fraction = residual_energy / total_energy
    exact_threshold = tolerance_value * max(1.0, math.sqrt(total_energy))
    exact = math.sqrt(residual_energy) <= exact_threshold

    return PotentialFit(
        potentials=potentials,
        predicted_edge_logits=predicted,
        residuals=residuals,
        gauge_vertices=tuple(gauge_vertices),
        total_energy=total_energy,
        gradient_energy=gradient_energy,
        residual_energy=residual_energy,
        gradient_fraction=gradient_fraction,
        residual_fraction=residual_fraction,
        orthogonality_error=orthogonality_error,
        energy_balance_error=energy_balance_error,
        exact=exact,
    )


def _connected_components(
    vertex_ids: Sequence[str], edges: Sequence[OrientedEdge]
) -> tuple[tuple[str, ...], ...]:
    adjacency = {vertex_id: set() for vertex_id in vertex_ids}
    for edge in edges:
        adjacency[edge.tail_id].add(edge.head_id)
        adjacency[edge.head_id].add(edge.tail_id)
    unseen = set(vertex_ids)
    components: list[tuple[str, ...]] = []
    while unseen:
        start = min(unseen)
        stack = [start]
        component: set[str] = set()
        while stack:
            vertex_id = stack.pop()
            if vertex_id in component:
                continue
            component.add(vertex_id)
            unseen.discard(vertex_id)
            stack.extend(adjacency[vertex_id].difference(component))
        components.append(tuple(sorted(component)))
    return tuple(components)


def _solve_linear_system(matrix: Sequence[Sequence[float]], rhs: Sequence[float]) -> list[float]:
    """Solve a nonsingular dense system using partial-pivoted elimination."""

    size = len(rhs)
    if size == 0:
        return []
    augmented = [list(row) + [float(value)] for row, value in zip(matrix, rhs)]
    if len(augmented) != size or any(len(row) != size + 1 for row in augmented):
        raise ValueError("linear system dimensions do not match")
    matrix_scale = max(abs(value) for row in augmented for value in row[:-1])
    pivot_tolerance = max(matrix_scale, 1.0) * 1e-14

    for column in range(size):
        pivot = max(range(column, size), key=lambda row: abs(augmented[row][column]))
        if abs(augmented[pivot][column]) <= pivot_tolerance:
            raise ValueError("potential normal equations are singular or ill-conditioned")
        if pivot != column:
            augmented[column], augmented[pivot] = augmented[pivot], augmented[column]
        pivot_value = augmented[column][column]
        for row in range(column + 1, size):
            factor = augmented[row][column] / pivot_value
            if factor == 0.0:
                continue
            augmented[row][column] = 0.0
            for entry in range(column + 1, size + 1):
                augmented[row][entry] -= factor * augmented[column][entry]

    solution = [0.0 for _ in range(size)]
    for row in range(size - 1, -1, -1):
        remainder = math.fsum(
            augmented[row][column] * solution[column]
            for column in range(row + 1, size)
        )
        solution[row] = (augmented[row][-1] - remainder) / augmented[row][row]
    return solution


@dataclass(frozen=True, slots=True)
class TwoFormAlignment:
    """Alignment summary for human and model signed face circulations."""

    n_faces: int
    cosine_similarity: float | None
    pearson_correlation: float | None
    mean_absolute_error: float
    root_mean_squared_error: float
    sign_agreement: float


def two_form_alignment(
    human_face_values: Mapping[str, float],
    model_face_values: Mapping[str, float],
) -> TwoFormAlignment:
    """Compare two discrete 2-forms on exactly the same non-empty face set."""

    if not isinstance(human_face_values, Mapping):
        raise TypeError("human_face_values must be a mapping")
    face_ids = set(human_face_values)
    if not face_ids:
        raise ValueError("face-value mappings cannot be empty")
    human = _complete_numeric_mapping("human_face_values", human_face_values, face_ids)
    model = _complete_numeric_mapping("model_face_values", model_face_values, face_ids)
    ordered_ids = tuple(sorted(face_ids))
    human_values = tuple(human[face_id] for face_id in ordered_ids)
    model_values = tuple(model[face_id] for face_id in ordered_ids)
    count = len(ordered_ids)

    dot = math.fsum(a * b for a, b in zip(human_values, model_values))
    human_norm = math.sqrt(math.fsum(value * value for value in human_values))
    model_norm = math.sqrt(math.fsum(value * value for value in model_values))
    cosine = None if human_norm == 0.0 or model_norm == 0.0 else dot / (human_norm * model_norm)

    human_mean = math.fsum(human_values) / count
    model_mean = math.fsum(model_values) / count
    human_centered = tuple(value - human_mean for value in human_values)
    model_centered = tuple(value - model_mean for value in model_values)
    human_variation = math.fsum(value * value for value in human_centered)
    model_variation = math.fsum(value * value for value in model_centered)
    if count < 2 or human_variation == 0.0 or model_variation == 0.0:
        pearson = None
    else:
        pearson = math.fsum(
            a * b for a, b in zip(human_centered, model_centered)
        ) / math.sqrt(human_variation * model_variation)

    differences = tuple(a - b for a, b in zip(human_values, model_values))
    mean_absolute_error = math.fsum(abs(value) for value in differences) / count
    root_mean_squared_error = math.sqrt(
        math.fsum(value * value for value in differences) / count
    )
    sign_agreement = math.fsum(
        1.0 if _sign(a) == _sign(b) else 0.0
        for a, b in zip(human_values, model_values)
    ) / count
    return TwoFormAlignment(
        n_faces=count,
        cosine_similarity=cosine,
        pearson_correlation=pearson,
        mean_absolute_error=mean_absolute_error,
        root_mean_squared_error=root_mean_squared_error,
        sign_agreement=sign_agreement,
    )


def _sign(value: float) -> int:
    if value > 0.0:
        return 1
    if value < 0.0:
        return -1
    return 0

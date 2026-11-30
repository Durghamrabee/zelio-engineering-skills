"""Orchestrate existing offline engines without changing their project formats."""

from dataclasses import asdict

from .capabilities import hardware_record
from .engineering.engine import analyze
from .engineering.hardware_engine import Requirements, expanded, recommend
from .engineering.reports import tables
from .fbd.graph import compile_graph
from .fbd.simulation import simulate as simulate_fbd
from .formal.lean import verify
from .formal.model import compile_project
from .industrial.communication import simulate as simulate_communication
from .industrial.configuration import configuration
from .industrial.integration import analog_simulate, project_report


def workflow(project, *, requirements=None, config=None, samples=None, formal=False):
    if not isinstance(project, dict):
        raise ValueError("Expected a JSON project object")
    if requirements is not None and not isinstance(requirements, dict):
        raise ValueError("Requirements must be a JSON object")
    if samples is not None and config is None and project.get("config_version") != 1:
        raise ValueError("Analog samples require --configuration or a configuration project")
    result = {"workflow_version": 1, "offline_only": True}
    binding = None
    if project.get("schema_version") == 2:
        findings, traces = analyze(project)
        result["report"] = tables(project, findings, traces)
        if any(issue.code == "schema" for issue in findings):
            result.update(valid=False, design="LD state worksheet", formal={"status": "blocked_by_validation"})
            return result
        hardware = project["hardware"]
        binding = project
        result.update(valid=findings.valid, design="engineering worksheet", requirements=project["requirements"])
        result["allocation"] = {name: project[name] for name in ("digital_inputs", "analog_inputs", "digital_outputs")}
    elif project.get("fbd_version") == 1:
        graph, findings = compile_graph(project)
        traces = simulate_fbd(graph, findings) if graph else []
        result.update(valid=findings.valid, design="FBD graph",
                      report={"validation": [asdict(item) for item in findings], "simulation": traces})
        if graph is None:
            result["formal"] = {"status": "blocked_by_validation"}
            return result
        hardware = project["hardware"] | {"language": "FBD"}
        binding = project
        result["allocation"] = {name: project[name] for name in ("inputs", "outputs")}
        result["requirements"] = [project["description"]] if project.get("description") else []
    elif project.get("communication_version") == 1:
        observations = simulate_communication(project)
        result.update(valid=all(row["passed"] for row in observations), design="communications mock",
                      report={"simulation": observations})
        config = project["configuration"] if config is None else config
        if config != project["configuration"]:
            raise ValueError("Communication workflow configuration must match the mock specification")
        hardware = configuration(config)["hardware"]
    elif project.get("config_version") == 1:
        if config is None:
            config = project
        elif config != project:
            raise ValueError("Configuration workflow requires matching configuration documents")
        hardware = configuration(config)["hardware"]
        result.update(valid=True, design="industrial configuration", report={})
    else:
        raise ValueError("Use engineering v2, FBD v1, communication v1 or configuration v1")
    native_target = hardware["model"]
    result["hardware"] = expanded(hardware)
    result["valid"] &= result["hardware"]["compatible"]
    if config is not None:
        configured = configuration(config)
        result["configuration"] = configured
        native_target = configured["hardware"]["model"]
        if binding:
            result["binding"] = project_report(binding, configured)
            result["valid"] &= result["binding"]["offline_valid"]
        else:
            result["allocation"] = configured["allocated"]
        if samples is not None:
            result["report"]["analog_simulation"] = observations = analog_simulate(configured, samples)
            result["valid"] &= all(row["passed"] for row in observations)
    if requirements is not None:
        try:
            request = Requirements(**({"language": hardware.get("language", "LD")} | requirements))
        except TypeError as error:
            raise ValueError(f"Invalid recommendation requirements: {error}") from error
        result["recommendation"] = recommend(request)
        result["valid"] &= bool(result["recommendation"]["candidates"])
    result["native"] = hardware_record(native_target)["native"] | {
        "project_verification": "not_attempted",
        "scope": "Historical base-model evidence only. Configuration and design are unverified.",
    }
    result["formal"] = formal_stage(project, result["valid"], formal)
    return result


def formal_stage(project, valid, requested):
    if not valid:
        return {"status": "blocked_by_validation"}
    try:
        certificate = compile_project(project)
    except ValueError as error:
        return {"status": "unsupported", "reason": str(error)}
    if requested:
        return verify(certificate)
    return {"status": "available", "planned": certificate.theorems}

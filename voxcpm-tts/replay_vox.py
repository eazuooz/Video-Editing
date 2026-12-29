"""Replay fixed-shape inference blocks on one GPU without changing weights, seeds or sampling."""
import torch


def replay_step(step):
    stream = torch.cuda.Stream()
    graph = torch.cuda.CUDAGraph()
    inputs = output = None
    warmups = 3

    def run(*args):
        nonlocal inputs, output, warmups
        if warmups:
            warmups -= 1
            stream.wait_stream(torch.cuda.current_stream())
            with torch.cuda.stream(stream):
                y = step(*args)
            torch.cuda.current_stream().wait_stream(stream)
            return y
        first = inputs is None
        if first:
            inputs = [x.clone() for x in args]
            with torch.cuda.graph(graph, stream=stream):
                output = step(*inputs)
        else:
            for x, buf in zip(args, inputs, strict=True):
                if (x.shape, x.dtype, x.device) != (buf.shape, buf.dtype, buf.device):
                    return step(*args)
                buf.copy_(x)
        graph.replay()
        if first and not torch.equal(output, step(*args)):
            raise RuntimeError("First GPU replay changed the voice model output. Retry with YAM_VOX_REPLAY=0.")
        return output.clone()

    return run


def enable(model):
    # Prompt encoding, sampling, duration decisions and waveform decoding stay eager.
    est = model.feat_decoder.estimator
    est.forward = replay_step(est.forward)
    for lm in (model.base_lm, model.residual_lm):
        lm.forward_step = replay_step(lm.forward_step)

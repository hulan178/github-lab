#define TESTING
#include "upstream/train_gpt2.c"

enum { BATCH = 2, TOKENS = 8, VOCAB = 8, CHANNELS = 16 };

static float initial_weight(uint32_t *state) {
    *state ^= *state << 13;
    *state ^= *state >> 17;
    *state ^= *state << 5;
    return ((float)(*state >> 8) / 16777216.0f - 0.5f) * 0.10f;
}

static void initialize_model(GPT2 *model) {
    model->config = (GPT2Config){
        .max_seq_len = TOKENS, .vocab_size = VOCAB, .padded_vocab_size = VOCAB,
        .num_layers = 1, .num_heads = 2, .channels = CHANNELS
    };
    fill_in_parameter_sizes(model->param_sizes, model->config);
    for (int i = 0; i < NUM_PARAMETER_TENSORS; ++i) {
        model->num_parameters += model->param_sizes[i];
    }
    model->params_memory = malloc_and_point_parameters(&model->params, model->param_sizes);
    memset(model->params_memory, 0, model->num_parameters * sizeof(float));

    ParameterTensors *p = &model->params;
    float *weights[] = {p->wte, p->wpe, p->qkvw, p->attprojw, p->fcw, p->fcprojw};
    const size_t sizes[] = {VOCAB * CHANNELS, TOKENS * CHANNELS, 3 * CHANNELS * CHANNELS,
        CHANNELS * CHANNELS, 4 * CHANNELS * CHANNELS, 4 * CHANNELS * CHANNELS};
    uint32_t seed = 2026;
    for (int matrix = 0; matrix < 6; ++matrix) {
        for (size_t i = 0; i < sizes[matrix]; ++i) weights[matrix][i] = initial_weight(&seed);
    }
    for (int i = 0; i < CHANNELS; ++i) {
        p->ln1w[i] = p->ln2w[i] = p->lnfw[i] = 1.0f;
    }
}

static void fill_batch(int *inputs, int *targets, const int *starts) {
    for (int b = 0; b < BATCH; ++b) {
        for (int t = 0; t < TOKENS; ++t) {
            int position = b * TOKENS + t;
            inputs[position] = (starts[b] + t) % VOCAB;
            targets[position] = (inputs[position] + 1) % VOCAB;
        }
    }
}

static float token_accuracy(const GPT2 *model, const int *targets) {
    int correct = 0;
    for (int i = 0; i < BATCH * TOKENS; ++i) {
        const float *probs = model->acts.probs + i * model->config.padded_vocab_size;
        int best = 0;
        for (int token = 1; token < VOCAB; ++token) {
            if (probs[token] > probs[best]) best = token;
        }
        if (best == targets[i]) ++correct;
    }
    return (float)correct / (BATCH * TOKENS);
}

int main(int argc, char **argv) {
    long steps = 40;
    if (argc == 2) {
        char *end;
        steps = strtol(argv[1], &end, 10);
        if (end == argv[1] || *end || steps < 1 || steps > 10000) {
            fprintf(stderr, "Pass a training step count from 1 to 10000.\n");
            return 2;
        }
    } else if (argc != 1) {
        fprintf(stderr, "Usage: mini_train [steps]\n");
        return 2;
    }

    // Both batches follow the same rule. Evaluation uses two unseen starting positions.
    int inputs[BATCH * TOKENS], targets[BATCH * TOKENS];
    int heldout_inputs[BATCH * TOKENS], heldout_targets[BATCH * TOKENS];
    const int train_starts[BATCH] = {0, 3};
    const int heldout_starts[BATCH] = {1, 5};
    fill_batch(inputs, targets, train_starts);
    fill_batch(heldout_inputs, heldout_targets, heldout_starts);

    GPT2 model = {0};
    initialize_model(&model);
    printf("parameters=%zu\n", model.num_parameters);
    for (int step = 0; step <= steps; ++step) {
        // Evaluate before the training forward pass so gradients always use training activations.
        gpt2_forward(&model, heldout_inputs, heldout_targets, BATCH, TOKENS);
        float heldout_loss = model.mean_loss;
        float heldout_accuracy = token_accuracy(&model, heldout_targets);
        gpt2_forward(&model, inputs, targets, BATCH, TOKENS);
        if (!isfinite(model.mean_loss) || !isfinite(heldout_loss)) {
            gpt2_free(&model);
            return 1;
        }
        if (step == 0) puts("step,loss,probability_of_first_target,heldout_loss,heldout_accuracy");
        printf("%d,%.6f,%.6f,%.6f,%.6f\n", step, model.mean_loss,
            model.acts.probs[targets[0]], heldout_loss, heldout_accuracy);
        if (step == steps) break;
        gpt2_zero_grad(&model);
        gpt2_backward(&model);
        gpt2_update(&model, 0.015f, 0.9f, 0.999f, 1e-8f, 0.0f, step + 1);
    }
    gpt2_free(&model);
    return 0;
}

// Optional comparison to the pinned llama.cpp build. No server or network.
#include "llama.h"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

static void check(bool valid, const char *reason) {
    if (!valid) throw std::runtime_error(reason);
}

int main(int argc, char **argv) {
    try {
        check(argc==3, "Give a GGUF path and the number of loops (1, 2 or 4)");
        const int loops=std::stoi(argv[2]);
        check(loops==1 || loops==2 || loops==4, "Unsupported loop setting");
        llama_backend_init();
        auto opts=llama_model_default_params();
        opts.n_gpu_layers=0;
        opts.load_mode=LLAMA_LOAD_MODE_MMAP;
        opts.use_extra_bufts=false;
        llama_model_kv_override extra[3]{};
        std::strcpy(extra[0].key,"dory2.num_loops");
        extra[0].tag=LLAMA_KV_OVERRIDE_TYPE_INT;
        extra[0].val_i64=loops;
        std::strcpy(extra[1].key,"dory2.recurrent_kv_cache_mode");
        extra[1].tag=LLAMA_KV_OVERRIDE_TYPE_STR;
        std::strcpy(extra[1].val_str,"per_loop");
        opts.kv_overrides=extra;
        auto *model=llama_model_load_from_file(argv[1],opts);
        check(model,"Load failed");
        auto *vocab=llama_model_get_vocab(model);
        const int total=llama_vocab_n_tokens(vocab);
        check(total==131072,"Unexpected vocabulary size");
        auto cfg=llama_context_default_params();
        cfg.n_ctx=256;
        cfg.n_batch=256;
        cfg.n_ubatch=256;
        cfg.n_threads=1;
        cfg.n_threads_batch=1;
        cfg.flash_attn_type=LLAMA_FLASH_ATTN_TYPE_DISABLED;
        cfg.type_k=GGML_TYPE_F32;
        cfg.type_v=GGML_TYPE_F32;
        auto *ctx=llama_init_from_model(model,cfg);
        check(ctx,"Context failed");
        int id,n;
        while (std::cin >> id >> n) {
            check(0<n && n<240,"Invalid input size");
            std::vector<llama_token> tokens(n+6);
            std::array<int,7> path{};
            for (int i=0;i<n;++i) {
                std::cin >> tokens[i];
                check(tokens[i]>=0 && tokens[i]<total,"Invalid input");
            }
            for (int i=0;i<7;++i) {
                std::cin >> path[i];
                check(path[i]>=0 && path[i]<total,"Invalid target");
                if (i<6) tokens[n+i]=path[i];
            }
            int bytes=0;
            std::cin >> bytes;
            check(bytes>0 && bytes<=65536 && std::cin.get()=='\n',"Invalid prompt length");
            std::string prompt(bytes,' ');
            std::cin.read(prompt.data(),bytes);
            check(std::cin.good(),"Truncated prompt");
            std::vector<llama_token> encoded(bytes+64);
            int m=llama_tokenize(vocab,prompt.data(),bytes,encoded.data(),encoded.size(),false,true);
            bool same=m==n && std::equal(encoded.begin(),encoded.begin()+n,tokens.begin());
            llama_memory_clear(llama_get_memory(ctx),true);
            auto *batch=llama_batch_ext_init(ctx);
            check(batch,"Batch creation failed");
            for (int j=0;j<n+6;++j) {
                llama_pos pos=j;
                int k=llama_batch_ext_add_token(batch,0,tokens[j]);
                check(k==j,"Missing position");
                check(llama_batch_ext_set_pos(batch,j,&pos),"Setting position failed");
                check(llama_batch_ext_set_output_logits(batch,j,j>=n-1),"Logit mask failed");
            }
            check(llama_process(ctx,LLAMA_PROCESS_TYPE_DECODE,batch)==0,"Causal pass failed");
            std::cout << id << ',' << loops << ',' << int(same);
            for (int i=0;i<7;++i) {
                auto *s=llama_get_logits_ith(ctx,n-1+i);
                check(s,"Missing scores");
                int rank=1;
                for (int j=0;j<total;++j) {
                    check(std::isfinite(s[j]),"Nonfinite score");
                    if (s[j]>s[path[i]] || (s[j]==s[path[i]] && j<path[i])) ++rank;
                }
                std::cout << ',' << rank;
            }
            std::cout << std::endl;
            llama_batch_ext_free(batch);
        }
        llama_free(ctx);
        llama_model_free(model);
        llama_backend_free();
        return 0;
    } catch (std::exception &e) {
        std::cerr << e.what()<< "\n";
        return 1;
    }
}

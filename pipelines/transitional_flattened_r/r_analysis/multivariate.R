check.and.install.Package<-function(package_name){
    if(!package_name%in%installed.packages()){
        install.packages(package_name, dependencies = TRUE, repos = "http://cran.us.r-project.org")
    }
    library(package_name, character.only = TRUE)
}

check.and.install.Package("survival")
check.and.install.Package("plotly")

args = commandArgs(trailingOnly=TRUE)

if (length(args)==0) {
    print("length -> 0")
} else if (length(args) == 1) {
    print("One file more. Results file")
} else if (length(args)>1) {
    print(args[1])

    my_data = read.csv(file = args[1], stringsAsFactors = TRUE)

    my_data$X <- NULL
    my_data$cip <- NULL
    my_data$numeric_gender <- NULL
    my_data$age <- NULL
    my_data$numeric_age_group <- NULL
    my_data$numeric_exposition <- NULL
    my_data$cancer <- NULL
    my_data$from_lleida <- NULL
    my_data$exposition <- NULL
    my_data$ddd_exposition <- NULL
    my_data$categroy_exposition <- NULL
    my_data$total_years_exposition <- NULL
    my_data %>% filter(age_group %in% c("50-59", "60-69", "70-79", "80-89", "90-110"))->my_data
    head(my_data)

    # INFO: Relevel: nivell de referencia, l'home 1.4 mes risc que les dones (ja que dones variable referencia)
    my_data$gender <- relevel(my_data$gender, ref = 'Female')
    my_data$age_group <- relevel(my_data$age_group, ref = '50-59')
    my_data$category_years_exposition <- relevel(my_data$category_years_exposition, ref = '0_years')
    my_data$imc_group <- relevel(my_data$imc_group, ref = 'normal')
    head(my_data)

    # Gets years_observed and numeric_cancer from dataset, and do coxph with our data filtered before.
    res.cox1 <- coxph(Surv(years_observed, numeric_cancer) ~., data =  my_data)
    res.cox1
    summary(res.cox1)
    s <- summary(res.cox1)
    capture.output(s, file = args[2])
}
